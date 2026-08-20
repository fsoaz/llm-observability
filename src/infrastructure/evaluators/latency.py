"""Deterministic per-case latency metrics and distribution aggregation."""

from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite
from typing import ClassVar, Literal

from src.domain.evaluators import EvaluationCase, EvaluationResult

LatencyMetric = Literal[
    "total_ms",
    "retrieval_ms",
    "reranking_ms",
    "generation_ms",
    "tool_ms",
    "validation_ms",
]


@dataclass(frozen=True, slots=True)
class LatencyAggregates:
    """Distribution statistics for one latency metric, in milliseconds."""

    average: float
    p50: float
    p90: float
    p95: float
    p99: float


class LatencyEvaluator:
    """Read one application-supplied millisecond timing from case metadata."""

    name = "latency"
    version = "1.0.0"
    supported_metrics: ClassVar[frozenset[str]] = frozenset(
        {
            "total_ms",
            "retrieval_ms",
            "reranking_ms",
            "generation_ms",
            "tool_ms",
            "validation_ms",
        }
    )

    def __init__(self, metric: LatencyMetric) -> None:
        if metric not in self.supported_metrics:
            raise ValueError(f"unsupported latency metric: {metric}")
        self.metric = metric

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        value = case.metadata.get(self.metric)
        score = _validated_latency(value, name=self.metric)

        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name=self.metric,
            score=score,
            passed=True,
            details={"unit": "ms"},
        )


def aggregate_latency(values: Iterable[float]) -> LatencyAggregates:
    """Aggregate one latency distribution using linear interpolation.

    Percentile position is ``(sample_count - 1) * percentile``. A fractional
    position is interpolated between its two surrounding sorted samples.
    """

    samples = sorted(_validated_latency(value, name="latency") for value in values)
    if not samples:
        raise ValueError("latency aggregation requires at least one value")

    return LatencyAggregates(
        average=sum(samples) / len(samples),
        p50=_percentile(samples, 0.50),
        p90=_percentile(samples, 0.90),
        p95=_percentile(samples, 0.95),
        p99=_percentile(samples, 0.99),
    )


def _percentile(sorted_values: list[float], percentile: float) -> float:
    position = (len(sorted_values) - 1) * percentile
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(sorted_values) - 1)
    fraction = position - lower_index
    lower = sorted_values[lower_index]
    upper = sorted_values[upper_index]
    return lower + (upper - lower) * fraction


def _validated_latency(value: object, *, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    numeric_value = float(value)
    if not isfinite(numeric_value) or numeric_value < 0:
        raise ValueError(f"{name} must be a finite non-negative number")
    return numeric_value
