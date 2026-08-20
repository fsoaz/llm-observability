"""Baseline promotion use-case tests."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.application.baselines import get_baseline, promote_baseline
from src.domain.baselines import Baseline, BaselineRunNotCompletedError
from src.domain.evaluation_runs import EvaluationRun, EvaluationRunStatus


def _run(status: EvaluationRunStatus) -> EvaluationRun:
    now = datetime.now(UTC)
    return EvaluationRun(
        id=10,
        experiment_id=20,
        dataset_id=30,
        status=status,
        started_at=None if status is EvaluationRunStatus.PENDING else now,
        completed_at=(
            now
            if status
            in {
                EvaluationRunStatus.COMPLETED,
                EvaluationRunStatus.FAILED,
                EvaluationRunStatus.CANCELLED,
            }
            else None
        ),
        total_cases=1 if status is EvaluationRunStatus.COMPLETED else 0,
        successful_cases=1 if status is EvaluationRunStatus.COMPLETED else 0,
        failed_cases=0,
        metadata={},
    )


@pytest.mark.asyncio
async def test_promotes_completed_run_and_replaces_repository_value() -> None:
    now = datetime.now(UTC)
    expected = Baseline(1, 1, 10, now, "quality-owner")
    baselines = AsyncMock()
    baselines.replace_for_project.return_value = expected
    projects = AsyncMock()
    projects.get.return_value = SimpleNamespace(id=1)
    runs = AsyncMock()
    runs.get.return_value = _run(EvaluationRunStatus.COMPLETED)
    experiments = AsyncMock()
    experiments.get.return_value = SimpleNamespace(id=20, project_id=1)

    baseline = await promote_baseline(
        baseline_repository=baselines,
        project_repository=projects,
        run_repository=runs,
        experiment_repository=experiments,
        project_id=1,
        evaluation_run_id=10,
        created_by="quality-owner",
    )

    assert baseline == expected
    baselines.replace_for_project.assert_awaited_once_with(
        project_id=1,
        evaluation_run_id=10,
        created_by="quality-owner",
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "run_status",
    [
        EvaluationRunStatus.PENDING,
        EvaluationRunStatus.RUNNING,
        EvaluationRunStatus.FAILED,
        EvaluationRunStatus.CANCELLED,
    ],
)
async def test_rejects_every_non_completed_status(
    run_status: EvaluationRunStatus,
) -> None:
    projects = AsyncMock()
    projects.get.return_value = SimpleNamespace(id=1)
    runs = AsyncMock()
    runs.get.return_value = _run(run_status)

    with pytest.raises(BaselineRunNotCompletedError, match=run_status.value):
        await promote_baseline(
            baseline_repository=AsyncMock(),
            project_repository=projects,
            run_repository=runs,
            experiment_repository=AsyncMock(),
            project_id=1,
            evaluation_run_id=10,
            created_by="owner",
        )


@pytest.mark.asyncio
async def test_get_baseline_validates_project_before_lookup() -> None:
    projects = AsyncMock()
    projects.get.return_value = SimpleNamespace(id=1)
    baselines = AsyncMock()
    baselines.get_by_project.return_value = None

    result = await get_baseline(
        baseline_repository=baselines,
        project_repository=projects,
        project_id=1,
    )

    assert result is None
    baselines.get_by_project.assert_awaited_once_with(1)
