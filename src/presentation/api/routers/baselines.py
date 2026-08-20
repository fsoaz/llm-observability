"""Project baseline API endpoints."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.baselines import get_baseline, promote_baseline
from src.domain.baselines import (
    Baseline,
    BaselineRunNotCompletedError,
    BaselineRunProjectMismatchError,
    EvaluationRunNotFoundForBaselineError,
)
from src.domain.projects import ProjectNotFoundError
from src.infrastructure.persistence.baseline_repository import (
    SqlAlchemyBaselineRepository,
)
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.evaluation_run_repository import (
    SqlAlchemyEvaluationRunRepository,
)
from src.infrastructure.persistence.experiment_repository import (
    SqlAlchemyExperimentRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)

router = APIRouter(prefix="/projects/{project_id}/baseline", tags=["baselines"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


class PromoteBaselineRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    evaluation_run_id: int = Field(gt=0)
    created_by: str = Field(min_length=1, max_length=255)


class BaselineResponse(BaseModel):
    id: int
    project_id: int
    evaluation_run_id: int
    created_at: datetime
    created_by: str

    @classmethod
    def from_domain(cls, baseline: Baseline) -> "BaselineResponse":
        return cls(
            id=baseline.id,
            project_id=baseline.project_id,
            evaluation_run_id=baseline.evaluation_run_id,
            created_at=baseline.created_at,
            created_by=baseline.created_by,
        )


@router.post("", response_model=BaselineResponse, status_code=status.HTTP_200_OK)
async def promote_baseline_endpoint(
    project_id: int,
    request: PromoteBaselineRequest,
    session: SessionDependency,
) -> BaselineResponse:
    try:
        baseline = await promote_baseline(
            baseline_repository=SqlAlchemyBaselineRepository(session),
            project_repository=SqlAlchemyProjectRepository(session),
            run_repository=SqlAlchemyEvaluationRunRepository(session),
            experiment_repository=SqlAlchemyExperimentRepository(session),
            project_id=project_id,
            evaluation_run_id=request.evaluation_run_id,
            created_by=request.created_by,
        )
    except (
        ProjectNotFoundError,
        EvaluationRunNotFoundForBaselineError,
    ) as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except BaselineRunNotCompletedError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except BaselineRunProjectMismatchError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return BaselineResponse.from_domain(baseline)


@router.get("", response_model=BaselineResponse)
async def get_baseline_endpoint(
    project_id: int,
    session: SessionDependency,
) -> BaselineResponse:
    try:
        baseline = await get_baseline(
            baseline_repository=SqlAlchemyBaselineRepository(session),
            project_repository=SqlAlchemyProjectRepository(session),
            project_id=project_id,
        )
    except ProjectNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    if baseline is None:
        raise HTTPException(status_code=404, detail="Project baseline not found")
    return BaselineResponse.from_domain(baseline)
