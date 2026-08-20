"""Evaluation-run domain lifecycle."""

from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum
from typing import Protocol

from src.domain.datasets import JsonValue


class EvaluationRunStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class InvalidRunTransitionError(ValueError):
    """Raised when an evaluation run lifecycle transition is invalid."""


@dataclass(frozen=True, slots=True)
class EvaluationRun:
    """One execution of a dataset against an experiment."""

    id: int
    experiment_id: int
    dataset_id: int
    status: EvaluationRunStatus
    started_at: datetime | None
    completed_at: datetime | None
    total_cases: int
    successful_cases: int
    failed_cases: int
    metadata: dict[str, JsonValue]

    def start(self, at: datetime) -> "EvaluationRun":
        self._require_status(EvaluationRunStatus.PENDING, EvaluationRunStatus.RUNNING)
        return replace(self, status=EvaluationRunStatus.RUNNING, started_at=at)

    def complete(
        self,
        *,
        successful_cases: int,
        failed_cases: int,
        at: datetime,
    ) -> "EvaluationRun":
        self._require_status(EvaluationRunStatus.RUNNING, EvaluationRunStatus.COMPLETED)
        self._validate_counts(successful_cases, failed_cases)
        return replace(
            self,
            status=EvaluationRunStatus.COMPLETED,
            completed_at=at,
            total_cases=successful_cases + failed_cases,
            successful_cases=successful_cases,
            failed_cases=failed_cases,
        )

    def fail(self, at: datetime) -> "EvaluationRun":
        self._require_status(EvaluationRunStatus.RUNNING, EvaluationRunStatus.FAILED)
        return replace(self, status=EvaluationRunStatus.FAILED, completed_at=at)

    def cancel(self, at: datetime) -> "EvaluationRun":
        self._require_status(EvaluationRunStatus.RUNNING, EvaluationRunStatus.CANCELLED)
        return replace(self, status=EvaluationRunStatus.CANCELLED, completed_at=at)

    def _require_status(
        self,
        required: EvaluationRunStatus,
        target: EvaluationRunStatus,
    ) -> None:
        if self.status is not required:
            raise InvalidRunTransitionError(
                f"Cannot transition evaluation run from {self.status} to {target}"
            )

    @staticmethod
    def _validate_counts(successful_cases: int, failed_cases: int) -> None:
        if successful_cases < 0 or failed_cases < 0:
            raise ValueError("case counts must not be negative")


class EvaluationRunRepository(Protocol):
    async def create(
        self,
        *,
        experiment_id: int,
        dataset_id: int,
        metadata: dict[str, JsonValue],
    ) -> EvaluationRun: ...

    async def get(self, run_id: int) -> EvaluationRun | None: ...

    async def save(self, run: EvaluationRun) -> EvaluationRun: ...
