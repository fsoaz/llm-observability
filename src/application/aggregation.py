"""Run-level aggregation of individual evaluation results."""

from collections import defaultdict
from dataclasses import dataclass
from math import fsum, isfinite
from statistics import median

from src.domain.evaluators import EvaluationResult


@dataclass(frozen=True, slots=True)
class MetricAggregation:
    """Distribution and success statistics for one named metric."""

    metric_name: str
    count: int
    mean: float
    median: float
    p50: float
    p90: float
    p95: float
    p99: float
    success_rate: float


def aggregate_results(results: list[EvaluationResult]) -> list[MetricAggregation]:
    """Aggregate results independently by metric name in first-seen order."""

    groups: dict[str, list[EvaluationResult]] = defaultdict(list)
    for result in results:
        if not isfinite(result.score):
            raise ValueError(
                f"cannot aggregate non-finite score for metric '{result.metric_name}'"
            )
        groups[result.metric_name].append(result)

    aggregations: list[MetricAggregation] = []
    for metric_name, metric_results in groups.items():
        scores = sorted(result.score for result in metric_results)
        count = len(scores)
        aggregations.append(
            MetricAggregation(
                metric_name=metric_name,
                count=count,
                mean=fsum(scores) / count,
                median=float(median(scores)),
                p50=_percentile(scores, 0.50),
                p90=_percentile(scores, 0.90),
                p95=_percentile(scores, 0.95),
                p99=_percentile(scores, 0.99),
                success_rate=(
                    sum(result.passed for result in metric_results) / count
                ),
            )
        )
    return aggregations


def _percentile(sorted_values: list[float], percentile: float) -> float:
    position = (len(sorted_values) - 1) * percentile
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(sorted_values) - 1)
    fraction = position - lower_index
    lower = sorted_values[lower_index]
    upper = sorted_values[upper_index]
    return lower + (upper - lower) * fraction
