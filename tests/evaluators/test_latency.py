"""Latency evaluator and aggregation tests."""

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.infrastructure.evaluators.latency import (
    LatencyEvaluator,
    LatencyMetric,
    aggregate_latency,
)


@pytest.mark.parametrize(
    "metric",
    (
        "total_ms",
        "retrieval_ms",
        "reranking_ms",
        "generation_ms",
        "tool_ms",
        "validation_ms",
    ),
)
@pytest.mark.asyncio
async def test_latency_evaluator_emits_each_supported_metric(
    metric: LatencyMetric,
) -> None:
    evaluator: Evaluator = LatencyEvaluator(metric)

    result = await evaluator.evaluate(
        EvaluationCase(input="question", metadata={metric: 123.5})
    )

    assert result.evaluator_name == "latency"
    assert result.evaluator_version == "1.0.0"
    assert result.metric_name == metric
    assert result.score == 123.5
    assert result.passed is True
    assert result.details == {"unit": "ms"}


@pytest.mark.parametrize("metric", ("other_ms", "latency"))
def test_latency_evaluator_rejects_unsupported_metric(metric: str) -> None:
    with pytest.raises(ValueError, match="unsupported latency metric"):
        LatencyEvaluator(metric)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("value", "message"),
    [
        (None, "must be a number"),
        ("10", "must be a number"),
        (True, "must be a number"),
        (-1, "must be a finite non-negative number"),
        (float("inf"), "must be a finite non-negative number"),
    ],
)
@pytest.mark.asyncio
async def test_latency_evaluator_rejects_invalid_timing(
    value: object,
    message: str,
) -> None:
    metadata = {} if value is None else {"total_ms": value}

    with pytest.raises(ValueError, match=message):
        await LatencyEvaluator("total_ms").evaluate(
            EvaluationCase(input="question", metadata=metadata)  # type: ignore[arg-type]
        )


def test_latency_aggregation_matches_hand_computed_distribution() -> None:
    # Sorted positions are 0..10. Linear percentile position is 10 * p,
    # so p95 lies halfway between 90 and 100 and p99 is 90% of that interval.
    aggregates = aggregate_latency([100, 20, 80, 0, 60, 40, 10, 30, 50, 70, 90])

    assert aggregates.average == 50.0
    assert aggregates.p50 == 50.0
    assert aggregates.p90 == 90.0
    assert aggregates.p95 == 95.0
    assert aggregates.p99 == 99.0


def test_latency_aggregation_returns_sample_for_single_value() -> None:
    aggregates = aggregate_latency([12.5])

    assert aggregates.average == 12.5
    assert aggregates.p50 == 12.5
    assert aggregates.p90 == 12.5
    assert aggregates.p95 == 12.5
    assert aggregates.p99 == 12.5


def test_latency_aggregation_rejects_empty_distribution() -> None:
    with pytest.raises(ValueError, match="at least one value"):
        aggregate_latency([])
