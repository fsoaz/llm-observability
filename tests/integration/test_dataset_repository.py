"""PostgreSQL dataset repository tests."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.datasets import DatasetVersionAlreadyExistsError
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)


@pytest.mark.asyncio
async def test_repository_creates_versions_without_mutating_prior_version(
    integration_session: AsyncSession,
) -> None:
    project = await SqlAlchemyProjectRepository(integration_session).create(
        name="Enterprise RAG",
        slug="enterprise-rag",
        description=None,
    )
    repository = SqlAlchemyDatasetRepository(integration_session)
    first = await repository.create(
        project_id=project.id,
        name="Regression",
        version="v1",
        description=None,
        metadata={"owner": "quality"},
    )
    second = await repository.create(
        project_id=project.id,
        name="Regression",
        version="v2",
        description="Expanded cases",
        metadata={"owner": "quality", "case_count": 100},
    )

    assert first.version == "v1"
    assert second.version == "v2"
    assert first.id != second.id
    assert await repository.get(first.id) == first
    assert await repository.list_by_project(project.id) == [first, second]


@pytest.mark.asyncio
async def test_repository_rejects_duplicate_dataset_version(
    integration_session: AsyncSession,
) -> None:
    project = await SqlAlchemyProjectRepository(integration_session).create(
        name="Enterprise RAG",
        slug="enterprise-rag",
        description=None,
    )
    repository = SqlAlchemyDatasetRepository(integration_session)
    await repository.create(
        project_id=project.id,
        name="Regression",
        version="v1",
        description=None,
        metadata={},
    )

    with pytest.raises(DatasetVersionAlreadyExistsError, match="version 'v1'"):
        await repository.create(
            project_id=project.id,
            name="Regression",
            version="v1",
            description=None,
            metadata={},
        )
