"""Project use cases."""

from dataclasses import dataclass

from src.domain.projects import Project, ProjectRepository


@dataclass(frozen=True, slots=True)
class CreateProjectCommand:
    """Input for registering a project."""

    name: str
    slug: str
    description: str | None = None


async def create_project(
    repository: ProjectRepository,
    command: CreateProjectCommand,
) -> Project:
    """Register a new project."""

    return await repository.create(
        name=command.name,
        slug=command.slug,
        description=command.description,
    )


async def list_projects(repository: ProjectRepository) -> list[Project]:
    """List registered projects."""

    return await repository.list()


async def get_project(
    repository: ProjectRepository,
    project_id: int,
) -> Project | None:
    """Retrieve a project by identifier."""

    return await repository.get(project_id)
