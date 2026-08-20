"""PostgreSQL experiment repository tests."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.persistence.experiment_repository import (
    SqlAlchemyExperimentRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)


@pytest.mark.asyncio
async def test_repository_round_trips_arbitrary_configuration(
    integration_session: AsyncSession,
) -> None:
    project = await SqlAlchemyProjectRepository(integration_session).create(
        name="Enterprise RAG", slug="enterprise-rag", description=None
    )
    repository = SqlAlchemyExperimentRepository(integration_session)
    created = await repository.create(
        project_id=project.id,
        name="Reranker",
        configuration={"top_k": 20, "reranker": {"enabled": True}},
        git_commit="abc123",
        prompt_version="prompt-v2",
        model="gpt-5",
    )
    assert (await repository.get(created.id)) == created
    assert await repository.list_by_project(project.id) == [created]
