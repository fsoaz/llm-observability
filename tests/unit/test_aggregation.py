"""Per-metric aggregation tests with hand-computed distributions."""

from math import inf

import pytest

from src.application.aggregation import aggregate_results
from src.domain.evaluators import EvaluationResult


def _result(metric: str, score: float, *, passed: bool) -> EvaluationResult:
    return EvaluationResult(
        evaluator_name="test",
        evaluator_version="1.0.0",
        metric_name=metric,
        score=score,
        passed=passed,
    )


def test_aggregation_matches_hand_computed_per_metric_distributions() -> None:
    results = [
        _result("quality", float(score), passed=score >= 50)
        for score in range(0, 101, 10)
    ]
    results.extend(
        [
            _result("latency_ms", 10.0, passed=True),
            _result("latency_ms", 30.0, passed=False),
        ]
    )

    quality, latency = aggregate_results(results)

    assert quality.metric_name == "quality"
    assert quality.count == 11
    assert quality.mean == 50.0
    assert quality.median == 50.0
    assert quality.p50 == 50.0
    assert quality.p90 == 90.0
    assert quality.p95 == 95.0
    assert quality.p99 == 99.0
    assert quality.success_rate == pytest.approx(6 / 11)

    assert latency.metric_name == "latency_ms"
    assert latency.count == 2
    assert latency.mean == 20.0
    assert latency.median == 20.0
    assert latency.p50 == 20.0
    assert latency.p90 == 28.0
    assert latency.p95 == 29.0
    assert latency.p99 == pytest.approx(29.8)
    assert latency.success_rate == 0.5


def test_aggregation_returns_one_value_for_singleton_metric() -> None:
    aggregation = aggregate_results(
        [_result("mrr", 0.5, passed=True)]
    )[0]

    assert aggregation.count == 1
    assert aggregation.mean == 0.5
    assert aggregation.median == 0.5
    assert aggregation.p50 == 0.5
    assert aggregation.p90 == 0.5
    assert aggregation.p95 == 0.5
    assert aggregation.p99 == 0.5
    assert aggregation.success_rate == 1.0


def test_aggregation_returns_empty_list_for_no_results() -> None:
    assert aggregate_results([]) == []


def test_aggregation_rejects_non_finite_score() -> None:
    with pytest.raises(ValueError, match="non-finite score"):
        aggregate_results([_result("latency", inf, passed=False)])
