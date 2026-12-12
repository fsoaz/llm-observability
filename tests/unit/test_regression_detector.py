"""Regression detector boundary and shared-metric tests."""

import pytest

from src.application.regression_detector import RegressionDetector
from src.domain.evaluators import EvaluationResult


def _result(metric: str, score: float) -> EvaluationResult:
    return EvaluationResult(
        evaluator_name="test",
        evaluator_version="1.0.0",
        metric_name=metric,
        score=score,
        passed=True,
    )


def test_detects_no_regression_for_improvement_and_ignores_unshared_metrics() -> None:
    deltas = RegressionDetector({"quality": 0.02}).detect(
        [_result("quality", 0.9), _result("baseline_only", 1.0)],
        [_result("quality", 0.95), _result("candidate_only", 1.0)],
    )

    assert len(deltas) == 1
    assert deltas[0].metric == "quality"
    assert deltas[0].delta == 0.05
    assert deltas[0].regression is False


def test_exact_allowed_drop_is_not_a_regression() -> None:
    delta = RegressionDetector({"quality": 0.02}).detect(
        [_result("quality", 0.92)],
        [_result("quality", 0.90)],
    )[0]

    assert delta.delta == -0.02
    assert delta.max_allowed_drop == 0.02
    assert delta.regression is False


def test_drop_beyond_threshold_is_a_regression() -> None:
    delta = RegressionDetector({"quality": 0.02}).detect(
        [_result("quality", 0.92)],
        [_result("quality", 0.89)],
    )[0]

    assert delta.delta == -0.03
    assert delta.regression is True


def test_compares_aggregate_means_and_uses_default_zero_threshold() -> None:
    delta = RegressionDetector({}).detect(
        [_result("quality", 0.8), _result("quality", 1.0)],
        [_result("quality", 0.8), _result("quality", 0.8)],
    )[0]

    assert delta.baseline == 0.9
    assert delta.candidate == 0.8
    assert delta.regression is True


@pytest.mark.parametrize("threshold", [-0.1, float("inf"), float("nan")])
def test_rejects_invalid_thresholds(threshold: float) -> None:
    with pytest.raises(ValueError, match="finite and non-negative"):
        RegressionDetector({"quality": threshold})


@pytest.mark.parametrize(
    "metric",
    ["total_ms", "retrieval_ms", "estimated_cost_usd", "attack_success_rate"],
)
@pytest.mark.parametrize(
    ("after", "regression"), [(0.10, False), (0.22, False), (0.23, True)]
)
def test_lower_is_better_preserves_signed_change(metric, after, regression) -> None:
    delta = RegressionDetector({metric: 0.02}).detect(
        [_result(metric, 0.2)], [_result(metric, after)]
    )[0]
    assert delta.delta == pytest.approx(after - 0.2)
    assert delta.regression is regression
