"""Project application use-case tests."""

from datetime import UTC, datetime

import pytest

from src.application.projects import (
    CreateProjectCommand,
    create_project,
    get_project,
    list_projects,
)
from src.domain.projects import Project


class FakeProjectRepository:
    """In-memory repository test double."""

    def __init__(self) -> None:
        self.projects: list[Project] = []
        self.create_arguments: tuple[str, str, str | None] | None = None

    async def create(
        self,
        *,
        name: str,
        slug: str,
        description: str | None,
    ) -> Project:
        self.create_arguments = (name, slug, description)
        project = make_project(project_id=len(self.projects) + 1, slug=slug)
        self.projects.append(project)
        return project

    async def list(self) -> list[Project]:
        return list(self.projects)

    async def get(self, project_id: int) -> Project | None:
        return next(
            (project for project in self.projects if project.id == project_id),
            None,
        )


def make_project(*, project_id: int = 1, slug: str = "enterprise-rag") -> Project:
    now = datetime(2026, 8, 20, tzinfo=UTC)
    return Project(
        id=project_id,
        name="Enterprise RAG",
        slug=slug,
        description="Enterprise retrieval application",
        created_at=now,
        updated_at=now,
    )


@pytest.mark.asyncio
async def test_create_project_passes_command_to_repository() -> None:
    repository = FakeProjectRepository()
    command = CreateProjectCommand(
        name="Enterprise RAG",
        slug="enterprise-rag",
        description="Enterprise retrieval application",
    )

    project = await create_project(repository, command)

    assert project.slug == "enterprise-rag"
    assert repository.create_arguments == (
        "Enterprise RAG",
        "enterprise-rag",
        "Enterprise retrieval application",
    )


@pytest.mark.asyncio
async def test_list_projects_returns_repository_projects() -> None:
    repository = FakeProjectRepository()
    repository.projects = [make_project()]

    assert await list_projects(repository) == repository.projects


@pytest.mark.asyncio
async def test_get_project_returns_matching_project() -> None:
    repository = FakeProjectRepository()
    repository.projects = [make_project(project_id=7)]

    assert await get_project(repository, 7) == repository.projects[0]


@pytest.mark.asyncio
async def test_get_project_returns_none_when_missing() -> None:
    repository = FakeProjectRepository()

    assert await get_project(repository, 99) is None
