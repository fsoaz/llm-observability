"""Evaluation-run lifecycle tests."""

from datetime import UTC, datetime, timedelta

import pytest

from src.domain.evaluation_runs import (
    EvaluationRun,
    EvaluationRunStatus,
    InvalidRunTransitionError,
)


def pending_run() -> EvaluationRun:
    return EvaluationRun(1, 1, 1, EvaluationRunStatus.PENDING, None, None, 0, 0, 0, {})


def test_pending_run_starts() -> None:
    started_at = datetime.now(UTC)
    running = pending_run().start(started_at)
    assert running.status is EvaluationRunStatus.RUNNING
    assert running.started_at == started_at


def test_running_run_completes_with_counts() -> None:
    now = datetime.now(UTC)
    completed = (
        pending_run()
        .start(now)
        .complete(successful_cases=8, failed_cases=2, at=now + timedelta(seconds=1))
    )
    assert completed.status is EvaluationRunStatus.COMPLETED
    assert (
        completed.total_cases,
        completed.successful_cases,
        completed.failed_cases,
    ) == (
        10,
        8,
        2,
    )


@pytest.mark.parametrize("terminal", ["complete", "fail", "cancel"])
def test_terminal_run_cannot_return_to_running(terminal: str) -> None:
    now = datetime.now(UTC)
    running = pending_run().start(now)
    if terminal == "complete":
        ended = running.complete(successful_cases=1, failed_cases=0, at=now)
    else:
        ended = getattr(running, terminal)(now)
    with pytest.raises(InvalidRunTransitionError):
        ended.start(now)


def test_pending_run_cannot_complete_directly() -> None:
    with pytest.raises(InvalidRunTransitionError):
        pending_run().complete(successful_cases=1, failed_cases=0, at=datetime.now(UTC))


def test_completion_rejects_negative_counts() -> None:
    running = pending_run().start(datetime.now(UTC))
    with pytest.raises(ValueError, match="must not be negative"):
        running.complete(successful_cases=-1, failed_cases=0, at=datetime.now(UTC))
