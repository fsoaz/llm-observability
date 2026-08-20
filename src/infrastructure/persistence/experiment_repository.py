"""PostgreSQL-backed experiment repository."""

from typing import cast

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.datasets import JsonValue
from src.domain.experiments import Experiment
from src.infrastructure.persistence.models.experiment import ExperimentModel


class SqlAlchemyExperimentRepository:
    """Persist experiments through an async SQLAlchemy session."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        project_id: int,
        name: str,
        configuration: dict[str, JsonValue],
        git_commit: str,
        prompt_version: str,
        model: str,
    ) -> Experiment:
        record = ExperimentModel(
            project_id=project_id,
            name=name,
            configuration=cast(dict[str, object], configuration),
            git_commit=git_commit,
            prompt_version=prompt_version,
            model=model,
        )
        self._session.add(record)
        await self._session.commit()
        return self._to_domain(record)

    async def list_by_project(self, project_id: int) -> list[Experiment]:
        records = await self._session.scalars(
            select(ExperimentModel)
            .where(ExperimentModel.project_id == project_id)
            .order_by(ExperimentModel.id)
        )
        return [self._to_domain(record) for record in records]

    async def get(self, experiment_id: int) -> Experiment | None:
        record = await self._session.get(ExperimentModel, experiment_id)
        return None if record is None else self._to_domain(record)

    @staticmethod
    def _to_domain(record: ExperimentModel) -> Experiment:
        return Experiment(
            id=record.id,
            project_id=record.project_id,
            name=record.name,
            configuration=cast(dict[str, JsonValue], record.configuration),
            git_commit=record.git_commit,
            prompt_version=record.prompt_version,
            model=record.model,
            created_at=record.created_at,
        )
