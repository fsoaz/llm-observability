"""Dataset API endpoints."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, JsonValue
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.datasets import (
    CreateDatasetCommand,
    create_dataset,
    get_dataset,
    list_datasets,
)
from src.domain.datasets import Dataset, DatasetVersionAlreadyExistsError
from src.domain.projects import ProjectNotFoundError
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)

router = APIRouter(tags=["datasets"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


class CreateDatasetRequest(BaseModel):
    """Dataset version creation payload."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=255)
    version: str = Field(min_length=1, max_length=64)
    description: str | None = None
    metadata: dict[str, JsonValue] = Field(default_factory=dict)


class DatasetResponse(BaseModel):
    """Public dataset representation."""

    id: int
    project_id: int
    name: str
    version: str
    description: str | None
    created_at: datetime
    metadata: dict[str, JsonValue]

    @classmethod
    def from_domain(cls, dataset: Dataset) -> "DatasetResponse":
        return cls(
            id=dataset.id,
            project_id=dataset.project_id,
            name=dataset.name,
            version=dataset.version,
            description=dataset.description,
            created_at=dataset.created_at,
            metadata=dataset.metadata,
        )


@router.post(
    "/projects/{project_id}/datasets",
    response_model=DatasetResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_dataset_endpoint(
    project_id: int,
    request: CreateDatasetRequest,
    session: SessionDependency,
) -> DatasetResponse:
    dataset_repository = SqlAlchemyDatasetRepository(session)
    project_repository = SqlAlchemyProjectRepository(session)

    try:
        dataset = await create_dataset(
            dataset_repository,
            project_repository,
            CreateDatasetCommand(
                project_id=project_id,
                name=request.name,
                version=request.version,
                description=request.description,
                metadata=request.metadata,
            ),
        )
    except ProjectNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except DatasetVersionAlreadyExistsError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    return DatasetResponse.from_domain(dataset)


@router.get(
    "/projects/{project_id}/datasets",
    response_model=list[DatasetResponse],
)
async def list_datasets_endpoint(
    project_id: int,
    session: SessionDependency,
) -> list[DatasetResponse]:
    project_repository = SqlAlchemyProjectRepository(session)
    if await project_repository.get(project_id) is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    datasets = await list_datasets(SqlAlchemyDatasetRepository(session), project_id)
    return [DatasetResponse.from_domain(dataset) for dataset in datasets]


@router.get("/datasets/{dataset_id}", response_model=DatasetResponse)
async def get_dataset_endpoint(
    dataset_id: int,
    session: SessionDependency,
) -> DatasetResponse:
    dataset = await get_dataset(SqlAlchemyDatasetRepository(session), dataset_id)

    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")

    return DatasetResponse.from_domain(dataset)
