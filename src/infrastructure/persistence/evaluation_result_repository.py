"""PostgreSQL-backed evaluation-result repository."""

from typing import cast

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.datasets import JsonValue
from src.domain.evaluators import EvaluationResult
from src.infrastructure.persistence.models.evaluation_result import (
    EvaluationResultModel,
)


class SqlAlchemyEvaluationResultRepository:
    """Persist and retrieve individual evaluator results."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, result: EvaluationResult) -> EvaluationResult:
        if result.evaluation_run_id is None or result.test_case_id is None:
            raise ValueError(
                "evaluation_run_id and test_case_id are required for persistence"
            )
        record = EvaluationResultModel(
            evaluation_run_id=result.evaluation_run_id,
            test_case_id=result.test_case_id,
            evaluator_name=result.evaluator_name,
            evaluator_version=result.evaluator_version,
            metric_name=result.metric_name,
            score=result.score,
            passed=result.passed,
            details=cast(dict[str, object], result.details),
            created_at=result.created_at,
        )
        self._session.add(record)
        await self._session.commit()
        return self._to_domain(record)

    async def list_by_run(self, run_id: int) -> list[EvaluationResult]:
        statement = (
            select(EvaluationResultModel)
            .where(EvaluationResultModel.evaluation_run_id == run_id)
            .order_by(EvaluationResultModel.id)
        )
        records = await self._session.scalars(statement)
        return [self._to_domain(record) for record in records]

    @staticmethod
    def _to_domain(record: EvaluationResultModel) -> EvaluationResult:
        return EvaluationResult(
            id=record.id,
            evaluation_run_id=record.evaluation_run_id,
            test_case_id=record.test_case_id,
            evaluator_name=record.evaluator_name,
            evaluator_version=record.evaluator_version,
            metric_name=record.metric_name,
            score=record.score,
            passed=record.passed,
            details=cast(dict[str, JsonValue], record.details),
            created_at=record.created_at,
        )
