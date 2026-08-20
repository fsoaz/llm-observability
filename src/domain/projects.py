"""Project domain types."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Project:
    """An AI application registered for evaluation."""

    id: int
    name: str
    slug: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class ProjectSlugAlreadyExistsError(Exception):
    """Raised when a project slug is already registered."""

    def __init__(self, slug: str) -> None:
        super().__init__(f"A project with slug '{slug}' already exists")
        self.slug = slug


class ProjectNotFoundError(Exception):
    """Raised when a requested project does not exist."""

    def __init__(self, project_id: int) -> None:
        super().__init__(f"Project {project_id} not found")
        self.project_id = project_id


class ProjectRepository(Protocol):
    """Persistence contract for projects."""

    async def create(
        self,
        *,
        name: str,
        slug: str,
        description: str | None,
    ) -> Project:
        """Persist and return a project."""

    async def list(self) -> list[Project]:
        """Return all projects in creation order."""

    async def get(self, project_id: int) -> Project | None:
        """Return a project by identifier, if present."""
