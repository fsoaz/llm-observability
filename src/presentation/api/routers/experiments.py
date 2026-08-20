"""Experiment API endpoints."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, JsonValue
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.experiments import (
    CreateExperimentCommand,
    create_experiment,
    get_experiment,
    list_experiments,
)
from src.domain.experiments import Experiment
from src.domain.projects import ProjectNotFoundError
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.experiment_repository import (
    SqlAlchemyExperimentRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)

router = APIRouter(tags=["experiments"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


class CreateExperimentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=255)
    configuration: dict[str, JsonValue] = Field(default_factory=dict)
    git_commit: str = Field(min_length=1, max_length=255)
    prompt_version: str = Field(min_length=1, max_length=255)
    model: str = Field(min_length=1, max_length=255)


class ExperimentResponse(BaseModel):
    id: int
    project_id: int
    name: str
    configuration: dict[str, JsonValue]
    git_commit: str
    prompt_version: str
    model: str
    created_at: datetime

    @classmethod
    def from_domain(cls, experiment: Experiment) -> "ExperimentResponse":
        return cls(
            id=experiment.id,
            project_id=experiment.project_id,
            name=experiment.name,
            configuration=experiment.configuration,
            git_commit=experiment.git_commit,
            prompt_version=experiment.prompt_version,
            model=experiment.model,
            created_at=experiment.created_at,
        )


@router.post(
    "/projects/{project_id}/experiments",
    response_model=ExperimentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_experiment_endpoint(
    project_id: int,
    request: CreateExperimentRequest,
    session: SessionDependency,
) -> ExperimentResponse:
    try:
        experiment = await create_experiment(
            SqlAlchemyExperimentRepository(session),
            SqlAlchemyProjectRepository(session),
            CreateExperimentCommand(project_id=project_id, **request.model_dump()),
        )
    except ProjectNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return ExperimentResponse.from_domain(experiment)


@router.get(
    "/projects/{project_id}/experiments",
    response_model=list[ExperimentResponse],
)
async def list_experiments_endpoint(
    project_id: int,
    session: SessionDependency,
) -> list[ExperimentResponse]:
    project_repository = SqlAlchemyProjectRepository(session)
    if await project_repository.get(project_id) is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    experiments = await list_experiments(
        SqlAlchemyExperimentRepository(session), project_id
    )
    return [ExperimentResponse.from_domain(item) for item in experiments]


@router.get("/experiments/{experiment_id}", response_model=ExperimentResponse)
async def get_experiment_endpoint(
    experiment_id: int,
    session: SessionDependency,
) -> ExperimentResponse:
    experiment = await get_experiment(
        SqlAlchemyExperimentRepository(session), experiment_id
    )
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return ExperimentResponse.from_domain(experiment)
