"""Project API endpoints."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.projects import (
    CreateProjectCommand,
    create_project,
    get_project,
    list_projects,
)
from src.domain.projects import Project, ProjectSlugAlreadyExistsError
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)

router = APIRouter(prefix="/projects", tags=["projects"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


class CreateProjectRequest(BaseModel):
    """Project registration payload."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(
        min_length=1,
        max_length=255,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )
    description: str | None = None


class ProjectResponse(BaseModel):
    """Public project representation."""

    id: int
    name: str
    slug: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, project: Project) -> "ProjectResponse":
        return cls(
            id=project.id,
            name=project.name,
            slug=project.slug,
            description=project.description,
            created_at=project.created_at,
            updated_at=project.updated_at,
        )


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project_endpoint(
    request: CreateProjectRequest,
    session: SessionDependency,
) -> ProjectResponse:
    repository = SqlAlchemyProjectRepository(session)

    try:
        project = await create_project(
            repository,
            CreateProjectCommand(
                name=request.name,
                slug=request.slug,
                description=request.description,
            ),
        )
    except ProjectSlugAlreadyExistsError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    return ProjectResponse.from_domain(project)


@router.get("", response_model=list[ProjectResponse])
async def list_projects_endpoint(session: SessionDependency) -> list[ProjectResponse]:
    repository = SqlAlchemyProjectRepository(session)
    projects = await list_projects(repository)
    return [ProjectResponse.from_domain(project) for project in projects]


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project_endpoint(
    project_id: int,
    session: SessionDependency,
) -> ProjectResponse:
    repository = SqlAlchemyProjectRepository(session)
    project = await get_project(repository, project_id)

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return ProjectResponse.from_domain(project)
