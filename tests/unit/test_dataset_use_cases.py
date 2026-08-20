"""Dataset application and immutability tests."""

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime

import pytest

from src.application.datasets import (
    CreateDatasetCommand,
    create_dataset,
    get_dataset,
    list_datasets,
)
from src.domain.datasets import Dataset, JsonValue
from src.domain.projects import Project, ProjectNotFoundError


class FakeDatasetRepository:
    def __init__(self) -> None:
        self.datasets: list[Dataset] = []

    async def create(
        self,
        *,
        project_id: int,
        name: str,
        version: str,
        description: str | None,
        metadata: dict[str, JsonValue],
    ) -> Dataset:
        dataset = make_dataset(
            dataset_id=len(self.datasets) + 1,
            project_id=project_id,
            name=name,
            version=version,
            description=description,
            metadata=metadata,
        )
        self.datasets.append(dataset)
        return dataset

    async def list_by_project(self, project_id: int) -> list[Dataset]:
        return [item for item in self.datasets if item.project_id == project_id]

    async def get(self, dataset_id: int) -> Dataset | None:
        return next((item for item in self.datasets if item.id == dataset_id), None)


class FakeProjectRepository:
    def __init__(self, project: Project | None) -> None:
        self.project = project

    async def create(
        self,
        *,
        name: str,
        slug: str,
        description: str | None,
    ) -> Project:
        raise AssertionError("create is not used by dataset use cases")

    async def list(self) -> list[Project]:
        return [] if self.project is None else [self.project]

    async def get(self, project_id: int) -> Project | None:
        if self.project is not None and self.project.id == project_id:
            return self.project
        return None


def make_project() -> Project:
    now = datetime(2026, 8, 20, tzinfo=UTC)
    return Project(1, "Enterprise RAG", "enterprise-rag", None, now, now)


def make_dataset(
    *,
    dataset_id: int = 1,
    project_id: int = 1,
    name: str = "Regression",
    version: str = "v1",
    description: str | None = None,
    metadata: dict[str, JsonValue] | None = None,
) -> Dataset:
    return Dataset(
        id=dataset_id,
        project_id=project_id,
        name=name,
        version=version,
        description=description,
        created_at=datetime(2026, 8, 20, tzinfo=UTC),
        metadata={} if metadata is None else metadata,
    )


@pytest.mark.asyncio
async def test_create_dataset_creates_new_version_without_mutating_existing() -> None:
    repository = FakeDatasetRepository()
    project_repository = FakeProjectRepository(make_project())
    first = await create_dataset(
        repository,
        project_repository,
        CreateDatasetCommand(project_id=1, name="Regression", version="v1"),
    )

    second = await create_dataset(
        repository,
        project_repository,
        CreateDatasetCommand(project_id=1, name="Regression", version="v2"),
    )

    assert first.version == "v1"
    assert second.version == "v2"
    assert first.id != second.id


def test_dataset_entity_is_immutable() -> None:
    dataset = make_dataset()

    with pytest.raises(FrozenInstanceError):
        dataset.version = "v2"  # type: ignore[misc]


@pytest.mark.asyncio
async def test_create_dataset_rejects_missing_project() -> None:
    with pytest.raises(ProjectNotFoundError, match="Project 7 not found"):
        await create_dataset(
            FakeDatasetRepository(),
            FakeProjectRepository(None),
            CreateDatasetCommand(project_id=7, name="Regression", version="v1"),
        )


@pytest.mark.asyncio
async def test_list_and_get_dataset_delegate_to_repository() -> None:
    repository = FakeDatasetRepository()
    repository.datasets = [make_dataset()]

    assert await list_datasets(repository, 1) == repository.datasets
    assert await get_dataset(repository, 1) == repository.datasets[0]
    assert await get_dataset(repository, 999) is None
