"""PostgreSQL-backed baseline repository."""

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.baselines import Baseline
from src.infrastructure.persistence.models.baseline import BaselineModel


class SqlAlchemyBaselineRepository:
    """Persist the single active baseline for each project."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def replace_for_project(
        self,
        *,
        project_id: int,
        evaluation_run_id: int,
        created_by: str,
    ) -> Baseline:
        statement = (
            insert(BaselineModel)
            .values(
                project_id=project_id,
                evaluation_run_id=evaluation_run_id,
                created_by=created_by,
            )
            .on_conflict_do_update(
                index_elements=[BaselineModel.project_id],
                set_={
                    "evaluation_run_id": evaluation_run_id,
                    "created_by": created_by,
                    "created_at": func.now(),
                },
            )
            .returning(BaselineModel)
        )
        record = (await self._session.scalars(statement)).one()
        await self._session.commit()
        return self._to_domain(record)

    async def get_by_project(self, project_id: int) -> Baseline | None:
        record = await self._session.scalar(
            select(BaselineModel).where(BaselineModel.project_id == project_id)
        )
        return None if record is None else self._to_domain(record)

    @staticmethod
    def _to_domain(record: BaselineModel) -> Baseline:
        return Baseline(
            id=record.id,
            project_id=record.project_id,
            evaluation_run_id=record.evaluation_run_id,
            created_at=record.created_at,
            created_by=record.created_by,
        )
