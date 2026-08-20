"""Dataset domain types."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

type JsonValue = (
    None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
)


@dataclass(frozen=True, slots=True)
class Dataset:
    """An immutable versioned collection of evaluation cases."""

    id: int
    project_id: int
    name: str
    version: str
    description: str | None
    created_at: datetime
    metadata: dict[str, JsonValue]


class DatasetVersionAlreadyExistsError(Exception):
    """Raised when a dataset name/version already exists in a project."""

    def __init__(self, project_id: int, name: str, version: str) -> None:
        super().__init__(
            f"Dataset '{name}' version '{version}' already exists "
            f"in project {project_id}"
        )
        self.project_id = project_id
        self.name = name
        self.version = version


class DatasetNotFoundError(Exception):
    """Raised when a requested dataset does not exist."""

    def __init__(self, dataset_id: int) -> None:
        super().__init__(f"Dataset {dataset_id} not found")
        self.dataset_id = dataset_id


class DatasetRepository(Protocol):
    """Persistence contract for datasets."""

    async def create(
        self,
        *,
        project_id: int,
        name: str,
        version: str,
        description: str | None,
        metadata: dict[str, JsonValue],
    ) -> Dataset:
        """Persist a new dataset version."""

    async def list_by_project(self, project_id: int) -> list[Dataset]:
        """Return a project's dataset versions in creation order."""

    async def get(self, dataset_id: int) -> Dataset | None:
        """Return a dataset by identifier, if present."""
