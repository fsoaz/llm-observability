"""Per-metric regression detection and persisted-run comparison."""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from math import isfinite

from src.application.aggregation import aggregate_results
from src.domain.baselines import BaselineRepository
from src.domain.evaluation_runs import EvaluationRunRepository, EvaluationRunStatus
from src.domain.evaluators import EvaluationResult, EvaluationResultRepository
from src.domain.experiments import ExperimentRepository


@dataclass(frozen=True, slots=True)
class RegressionDelta:
    """One shared metric's candidate change from baseline."""

    metric: str
    baseline: float
    candidate: float
    delta: float
    max_allowed_drop: float
    regression: bool


class ComparisonRunNotFoundError(ValueError):
    def __init__(self, run_id: int) -> None:
        super().__init__(f"Evaluation run {run_id} not found")


class ComparisonRunNotCompletedError(ValueError):
    def __init__(self, run_id: int, status: str) -> None:
        super().__init__(
            f"Evaluation run {run_id} cannot be compared from status '{status}'"
        )


class ComparisonTargetMismatchError(ValueError):
    """Raised when runs do not represent a comparable project/dataset pair."""


class InactiveBaselineError(ValueError):
    """Raised when the supplied baseline is not the project's active baseline."""


class RegressionDetector:
    """Compare shared aggregate metrics using per-metric allowed drops."""

    def __init__(
        self,
        max_allowed_drop: Mapping[str, float],
        *,
        default_max_allowed_drop: float = 0.0,
    ) -> None:
        self.default_max_allowed_drop = self._validate_threshold(
            default_max_allowed_drop
        )
        self.max_allowed_drop = {
            metric: self._validate_threshold(value)
            for metric, value in max_allowed_drop.items()
        }
        if any(not metric for metric in self.max_allowed_drop):
            raise ValueError("metric names must not be empty")

    def detect(
        self,
        baseline_results: list[EvaluationResult],
        candidate_results: list[EvaluationResult],
    ) -> list[RegressionDelta]:
        baseline = {
            item.metric_name: item for item in aggregate_results(baseline_results)
        }
        candidate = {
            item.metric_name: item for item in aggregate_results(candidate_results)
        }
        deltas: list[RegressionDelta] = []
        for metric, baseline_value in baseline.items():
            candidate_value = candidate.get(metric)
            if candidate_value is None:
                continue
            threshold = self.max_allowed_drop.get(
                metric,
                self.default_max_allowed_drop,
            )
            decimal_delta = Decimal(str(candidate_value.mean)) - Decimal(
                str(baseline_value.mean)
            )
            decimal_threshold = Decimal(str(threshold))
            deltas.append(
                RegressionDelta(
                    metric=metric,
                    baseline=baseline_value.mean,
                    candidate=candidate_value.mean,
                    delta=float(decimal_delta),
                    max_allowed_drop=threshold,
                    regression=decimal_delta < -decimal_threshold,
                )
            )
        return deltas

    @staticmethod
    def _validate_threshold(value: float) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("max_allowed_drop must be a number")
        threshold = float(value)
        if not isfinite(threshold) or threshold < 0:
            raise ValueError("max_allowed_drop must be finite and non-negative")
        return threshold


async def compare_evaluation_runs(
    *,
    detector: RegressionDetector,
    run_repository: EvaluationRunRepository,
    result_repository: EvaluationResultRepository,
    experiment_repository: ExperimentRepository,
    baseline_repository: BaselineRepository,
    candidate_id: int,
    baseline_id: int,
) -> list[RegressionDelta]:
    """Validate and compare a candidate with its project's active baseline."""

    candidate = await run_repository.get(candidate_id)
    baseline = await run_repository.get(baseline_id)
    if candidate is None:
        raise ComparisonRunNotFoundError(candidate_id)
    if baseline is None:
        raise ComparisonRunNotFoundError(baseline_id)
    for run in (candidate, baseline):
        if run.status is not EvaluationRunStatus.COMPLETED:
            raise ComparisonRunNotCompletedError(run.id, run.status.value)

    candidate_experiment = await experiment_repository.get(candidate.experiment_id)
    baseline_experiment = await experiment_repository.get(baseline.experiment_id)
    if (
        candidate_experiment is None
        or baseline_experiment is None
        or candidate_experiment.project_id != baseline_experiment.project_id
        or candidate.dataset_id != baseline.dataset_id
    ):
        raise ComparisonTargetMismatchError(
            "Comparison runs must belong to the same project and dataset"
        )
    active = await baseline_repository.get_by_project(candidate_experiment.project_id)
    if active is None or active.evaluation_run_id != baseline_id:
        raise InactiveBaselineError(
            f"Evaluation run {baseline_id} is not the project's active baseline"
        )
    return detector.detect(
        await result_repository.list_by_run(baseline_id),
        await result_repository.list_by_run(candidate_id),
    )
