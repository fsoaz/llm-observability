"""Approved evaluation baseline domain types."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Baseline:
    """The active approved evaluation run for one project."""

    id: int
    project_id: int
    evaluation_run_id: int
    created_at: datetime
    created_by: str


class BaselineRepository(Protocol):
    """Persistence contract for the single active project baseline."""

    async def replace_for_project(
        self,
        *,
        project_id: int,
        evaluation_run_id: int,
        created_by: str,
    ) -> Baseline: ...

    async def get_by_project(self, project_id: int) -> Baseline | None: ...


class EvaluationRunNotFoundForBaselineError(ValueError):
    def __init__(self, run_id: int) -> None:
        super().__init__(f"Evaluation run {run_id} not found")


class BaselineRunNotCompletedError(ValueError):
    def __init__(self, run_id: int, status: str) -> None:
        super().__init__(
            f"Evaluation run {run_id} cannot be promoted from status '{status}'"
        )


class BaselineRunProjectMismatchError(ValueError):
    def __init__(self, run_id: int, project_id: int) -> None:
        super().__init__(
            f"Evaluation run {run_id} does not belong to project {project_id}"
        )
