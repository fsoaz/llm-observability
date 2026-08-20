"""PostgreSQL-backed test-case repository."""

from typing import cast

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.datasets import JsonValue
from src.domain.test_cases import NewTestCase, TestCase
from src.infrastructure.persistence.models.test_case import TestCaseModel


class SqlAlchemyTestCaseRepository:
    """Persist test cases through an async SQLAlchemy session."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, dataset_id: int, case: NewTestCase) -> TestCase:
        return (await self.bulk_create(dataset_id, [case]))[0]

    async def bulk_create(
        self,
        dataset_id: int,
        cases: list[NewTestCase],
    ) -> list[TestCase]:
        models = [self._to_model(dataset_id, case) for case in cases]
        self._session.add_all(models)
        await self._session.commit()
        return [self._to_domain(model) for model in models]

    async def list_by_dataset(
        self,
        dataset_id: int,
        *,
        tag: str | None = None,
    ) -> list[TestCase]:
        statement = select(TestCaseModel).where(TestCaseModel.dataset_id == dataset_id)
        if tag is not None:
            statement = statement.where(TestCaseModel.tags.contains([tag]))
        result = await self._session.scalars(statement.order_by(TestCaseModel.id))
        return [self._to_domain(model) for model in result]

    @staticmethod
    def _to_model(dataset_id: int, case: NewTestCase) -> TestCaseModel:
        return TestCaseModel(
            dataset_id=dataset_id,
            input=case.input,
            expected_output=case.expected_output,
            expected_context_ids=case.expected_context_ids,
            tags=case.tags,
            case_metadata=cast(dict[str, object], case.metadata),
        )

    @staticmethod
    def _to_domain(model: TestCaseModel) -> TestCase:
        return TestCase(
            id=model.id,
            dataset_id=model.dataset_id,
            input=model.input,
            expected_output=model.expected_output,
            expected_context_ids=model.expected_context_ids,
            tags=model.tags,
            metadata=cast(dict[str, JsonValue], model.case_metadata),
            created_at=model.created_at,
        )
