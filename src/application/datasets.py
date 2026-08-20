"""Dataset use cases."""

from dataclasses import dataclass, field

from src.domain.datasets import Dataset, DatasetRepository, JsonValue
from src.domain.projects import ProjectNotFoundError, ProjectRepository


@dataclass(frozen=True, slots=True)
class CreateDatasetCommand:
    """Input for creating an immutable dataset version."""

    project_id: int
    name: str
    version: str
    description: str | None = None
    metadata: dict[str, JsonValue] = field(default_factory=dict)


async def create_dataset(
    dataset_repository: DatasetRepository,
    project_repository: ProjectRepository,
    command: CreateDatasetCommand,
) -> Dataset:
    """Create a dataset version under an existing project."""

    if await project_repository.get(command.project_id) is None:
        raise ProjectNotFoundError(command.project_id)

    return await dataset_repository.create(
        project_id=command.project_id,
        name=command.name,
        version=command.version,
        description=command.description,
        metadata=command.metadata,
    )


async def list_datasets(
    repository: DatasetRepository,
    project_id: int,
) -> list[Dataset]:
    """List all dataset versions belonging to a project."""

    return await repository.list_by_project(project_id)


async def get_dataset(
    repository: DatasetRepository,
    dataset_id: int,
) -> Dataset | None:
    """Retrieve a dataset by identifier."""

    return await repository.get(dataset_id)
