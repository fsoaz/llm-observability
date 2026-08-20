"""PostgreSQL test-case repository tests."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.test_cases import NewTestCase
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)
from src.infrastructure.persistence.test_case_repository import (
    SqlAlchemyTestCaseRepository,
)


async def create_dataset(session: AsyncSession) -> int:
    project = await SqlAlchemyProjectRepository(session).create(
        name="Enterprise RAG",
        slug="enterprise-rag",
        description=None,
    )
    dataset = await SqlAlchemyDatasetRepository(session).create(
        project_id=project.id,
        name="Regression",
        version="v1",
        description=None,
        metadata={},
    )
    return dataset.id


@pytest.mark.asyncio
async def test_repository_bulk_creates_and_filters_by_tag(
    integration_session: AsyncSession,
) -> None:
    dataset_id = await create_dataset(integration_session)
    repository = SqlAlchemyTestCaseRepository(integration_session)

    created = await repository.bulk_create(
        dataset_id,
        [
            NewTestCase(input="Policy question", tags=["policy", "easy"]),
            NewTestCase(input="Security question", tags=["security"]),
        ],
    )

    assert len(created) == 2
    assert all(case.id > 0 for case in created)
    assert await repository.list_by_dataset(dataset_id) == created
    assert await repository.list_by_dataset(dataset_id, tag="policy") == [created[0]]
