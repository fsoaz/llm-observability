"""PostgreSQL-backed evaluation-run repository."""

from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.datasets import JsonValue
from src.domain.evaluation_runs import EvaluationRun, EvaluationRunStatus
from src.infrastructure.persistence.models.evaluation_run import EvaluationRunModel


class SqlAlchemyEvaluationRunRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        experiment_id: int,
        dataset_id: int,
        metadata: dict[str, JsonValue],
    ) -> EvaluationRun:
        record = EvaluationRunModel(
            experiment_id=experiment_id,
            dataset_id=dataset_id,
            run_metadata=cast(dict[str, object], metadata),
        )
        self._session.add(record)
        await self._session.commit()
        return self._to_domain(record)

    async def get(self, run_id: int) -> EvaluationRun | None:
        record = await self._session.get(EvaluationRunModel, run_id)
        return None if record is None else self._to_domain(record)

    async def save(self, run: EvaluationRun) -> EvaluationRun:
        record = await self._session.get(EvaluationRunModel, run.id)
        if record is None:
            raise ValueError(f"Evaluation run {run.id} not found")
        record.status = run.status.value
        record.started_at = run.started_at
        record.completed_at = run.completed_at
        record.total_cases = run.total_cases
        record.successful_cases = run.successful_cases
        record.failed_cases = run.failed_cases
        await self._session.commit()
        return self._to_domain(record)

    @staticmethod
    def _to_domain(record: EvaluationRunModel) -> EvaluationRun:
        return EvaluationRun(
            id=record.id,
            experiment_id=record.experiment_id,
            dataset_id=record.dataset_id,
            status=EvaluationRunStatus(record.status),
            started_at=record.started_at,
            completed_at=record.completed_at,
            total_cases=record.total_cases,
            successful_cases=record.successful_cases,
            failed_cases=record.failed_cases,
            metadata=cast(dict[str, JsonValue], record.run_metadata),
        )
