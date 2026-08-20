"""Test-case validation and use-case tests."""

from datetime import UTC, datetime

import pytest

from src.application.test_cases import bulk_create_test_cases, create_test_case
from src.domain.datasets import Dataset, DatasetNotFoundError, JsonValue
from src.domain.test_cases import NewTestCase
from src.domain.test_cases import TestCase as DomainTestCase


class FakeDatasetRepository:
    def __init__(self, dataset: Dataset | None) -> None:
        self.dataset = dataset

    async def create(self, **kwargs: object) -> Dataset:
        raise AssertionError("create is not used")

    async def list_by_project(self, project_id: int) -> list[Dataset]:
        return []

    async def get(self, dataset_id: int) -> Dataset | None:
        if self.dataset is not None and self.dataset.id == dataset_id:
            return self.dataset
        return None


class FakeTestCaseRepository:
    def __init__(self) -> None:
        self.cases: list[DomainTestCase] = []
        self.bulk_calls = 0

    async def create(self, dataset_id: int, case: NewTestCase) -> DomainTestCase:
        return (await self.bulk_create(dataset_id, [case]))[0]

    async def bulk_create(
        self,
        dataset_id: int,
        cases: list[NewTestCase],
    ) -> list[DomainTestCase]:
        self.bulk_calls += 1
        created = [
            make_case(index + 1, dataset_id, case)
            for index, case in enumerate(cases)
        ]
        self.cases.extend(created)
        return created

    async def list_by_dataset(
        self,
        dataset_id: int,
        *,
        tag: str | None = None,
    ) -> list[DomainTestCase]:
        return self.cases


def make_dataset() -> Dataset:
    return Dataset(1, 1, "Regression", "v1", None, datetime.now(UTC), {})


def make_case(case_id: int, dataset_id: int, case: NewTestCase) -> DomainTestCase:
    return DomainTestCase(
        case_id,
        dataset_id,
        case.input,
        case.expected_output,
        case.expected_context_ids,
        case.tags,
        case.metadata,
        datetime.now(UTC),
    )


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"input": "   "}, "input must not be empty"),
        (
            {"input": "question", "expected_context_ids": [""]},
            "expected_context_ids must not contain empty values",
        ),
        ({"input": "question", "tags": [""]}, "tags must not contain empty values"),
        (
            {"input": "question", "tags": ["easy", "easy"]},
            "tags must not contain duplicates",
        ),
    ],
)
def test_new_test_case_rejects_invalid_values(
    kwargs: dict[str, JsonValue],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        NewTestCase(**kwargs)  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_create_test_case_persists_valid_case() -> None:
    repository = FakeTestCaseRepository()

    created = await create_test_case(
        repository,
        FakeDatasetRepository(make_dataset()),
        1,
        NewTestCase(input="What is the refund policy?", tags=["policy"]),
    )

    assert created.input == "What is the refund policy?"
    assert repository.bulk_calls == 1


@pytest.mark.asyncio
async def test_bulk_create_uses_one_repository_operation() -> None:
    repository = FakeTestCaseRepository()

    created = await bulk_create_test_cases(
        repository,
        FakeDatasetRepository(make_dataset()),
        1,
        [NewTestCase(input="one"), NewTestCase(input="two")],
    )

    assert len(created) == 2
    assert repository.bulk_calls == 1


@pytest.mark.asyncio
async def test_create_rejects_missing_dataset() -> None:
    with pytest.raises(DatasetNotFoundError, match="Dataset 9 not found"):
        await create_test_case(
            FakeTestCaseRepository(),
            FakeDatasetRepository(None),
            9,
            NewTestCase(input="question"),
        )
