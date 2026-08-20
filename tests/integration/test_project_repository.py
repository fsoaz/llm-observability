"""PostgreSQL project repository tests."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.projects import ProjectSlugAlreadyExistsError
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)


@pytest.mark.asyncio
async def test_repository_creates_lists_and_gets_project(
    integration_session: AsyncSession,
) -> None:
    repository = SqlAlchemyProjectRepository(integration_session)

    created = await repository.create(
        name="Enterprise RAG",
        slug="enterprise-rag",
        description="Enterprise retrieval application",
    )

    assert created.id > 0
    assert created.name == "Enterprise RAG"
    assert created.created_at.tzinfo is not None
    assert await repository.get(created.id) == created
    assert await repository.list() == [created]


@pytest.mark.asyncio
async def test_repository_rejects_duplicate_slug(
    integration_session: AsyncSession,
) -> None:
    repository = SqlAlchemyProjectRepository(integration_session)
    await repository.create(name="First", slug="same-slug", description=None)

    with pytest.raises(ProjectSlugAlreadyExistsError, match="same-slug"):
        await repository.create(name="Second", slug="same-slug", description=None)
