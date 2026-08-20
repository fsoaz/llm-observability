"""Test-case use cases."""

from src.domain.datasets import DatasetNotFoundError, DatasetRepository
from src.domain.test_cases import NewTestCase, TestCase, TestCaseRepository


async def create_test_case(
    repository: TestCaseRepository,
    dataset_repository: DatasetRepository,
    dataset_id: int,
    case: NewTestCase,
) -> TestCase:
    """Add one case to an existing dataset."""

    await _require_dataset(dataset_repository, dataset_id)
    return await repository.create(dataset_id, case)


async def bulk_create_test_cases(
    repository: TestCaseRepository,
    dataset_repository: DatasetRepository,
    dataset_id: int,
    cases: list[NewTestCase],
) -> list[TestCase]:
    """Add many cases to an existing dataset in one operation."""

    await _require_dataset(dataset_repository, dataset_id)
    return await repository.bulk_create(dataset_id, cases)


async def list_test_cases(
    repository: TestCaseRepository,
    dataset_repository: DatasetRepository,
    dataset_id: int,
    *,
    tag: str | None = None,
) -> list[TestCase]:
    """List a dataset's cases, optionally filtered by tag."""

    await _require_dataset(dataset_repository, dataset_id)
    return await repository.list_by_dataset(dataset_id, tag=tag)


async def _require_dataset(
    repository: DatasetRepository,
    dataset_id: int,
) -> None:
    if await repository.get(dataset_id) is None:
        raise DatasetNotFoundError(dataset_id)
