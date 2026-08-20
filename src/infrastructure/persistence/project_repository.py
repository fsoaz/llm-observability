"""PostgreSQL-backed project repository."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.projects import Project, ProjectSlugAlreadyExistsError
from src.infrastructure.persistence.models.project import ProjectModel


class SqlAlchemyProjectRepository:
    """Persist projects through an async SQLAlchemy session."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        name: str,
        slug: str,
        description: str | None,
    ) -> Project:
        model = ProjectModel(name=name, slug=slug, description=description)
        self._session.add(model)

        try:
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            if await self._slug_exists(slug):
                raise ProjectSlugAlreadyExistsError(slug) from error
            raise

        await self._session.refresh(model)
        return self._to_domain(model)

    async def list(self) -> list[Project]:
        result = await self._session.scalars(
            select(ProjectModel).order_by(ProjectModel.id)
        )
        return [self._to_domain(model) for model in result]

    async def get(self, project_id: int) -> Project | None:
        model = await self._session.get(ProjectModel, project_id)
        return None if model is None else self._to_domain(model)

    async def _slug_exists(self, slug: str) -> bool:
        project_id = await self._session.scalar(
            select(ProjectModel.id).where(ProjectModel.slug == slug)
        )
        return project_id is not None

    @staticmethod
    def _to_domain(model: ProjectModel) -> Project:
        return Project(
            id=model.id,
            name=model.name,
            slug=model.slug,
            description=model.description,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
