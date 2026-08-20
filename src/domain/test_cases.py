"""Test-case domain types."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol

from src.domain.datasets import JsonValue


@dataclass(frozen=True, slots=True)
class TestCase:
    """One evaluation scenario in a versioned dataset."""

    id: int
    dataset_id: int
    input: str
    expected_output: str | None
    expected_context_ids: list[str]
    tags: list[str]
    metadata: dict[str, JsonValue]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class NewTestCase:
    """Validated input for an unpersisted test case."""

    input: str
    expected_output: str | None = None
    expected_context_ids: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, JsonValue] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.input.strip():
            raise ValueError("input must not be empty")
        if any(not context_id.strip() for context_id in self.expected_context_ids):
            raise ValueError("expected_context_ids must not contain empty values")
        if any(not tag.strip() for tag in self.tags):
            raise ValueError("tags must not contain empty values")
        if len(set(self.tags)) != len(self.tags):
            raise ValueError("tags must not contain duplicates")


class TestCaseRepository(Protocol):
    """Persistence contract for test cases."""

    async def create(self, dataset_id: int, case: NewTestCase) -> TestCase:
        """Persist one test case."""

    async def bulk_create(
        self,
        dataset_id: int,
        cases: list[NewTestCase],
    ) -> list[TestCase]:
        """Persist many test cases in one transaction."""

    async def list_by_dataset(
        self,
        dataset_id: int,
        *,
        tag: str | None = None,
    ) -> list[TestCase]:
        """Return a dataset's cases, optionally filtered by tag."""
