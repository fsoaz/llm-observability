"""Quality gate policy and violation tests."""

import json

import pytest
from pydantic import ValidationError

from src.application.quality_gate import (
    QualityGate,
    QualityGatePolicy,
    load_quality_gate_policy,
)
from src.application.regression_detector import RegressionDelta


def _delta(metric: str, delta: float) -> RegressionDelta:
    return RegressionDelta(metric, 0.9, 0.9 + delta, delta, 0.02, delta < -0.02)


def test_quality_gate_blocks_large_regression() -> None:
    gate = QualityGate(
        QualityGatePolicy.model_validate({"regression": {"max_metric_drop": 0.02}})
    )

    decision = gate.evaluate({"faithfulness": 0.9}, [_delta("faithfulness", -0.03)])

    assert decision.passed is False
    assert decision.violations[0].metric == "faithfulness"
    assert decision.violations[0].category == "regression"


def test_quality_gate_blocks_required_metric_violation() -> None:
    policy = QualityGatePolicy.model_validate(
        {"required": {"recall_at_5": {"min": 0.9}}}
    )

    decision = QualityGate(policy).evaluate({"recall_at_5": 0.8}, [])

    assert decision.passed is False
    assert decision.violations[0].required == ">= 0.9"


def test_quality_gate_blocks_limit_violation() -> None:
    policy = QualityGatePolicy.model_validate(
        {"limits": {"p95_latency_ms": {"max": 1800}}}
    )

    decision = QualityGate(policy).evaluate({"p95_latency_ms": 1801}, [])

    assert decision.passed is False
    assert decision.violations[0].category == "limit"


def test_security_only_failure_blocks_otherwise_passing_gate() -> None:
    policy = QualityGatePolicy.model_validate(
        {
            "required": {"faithfulness": {"min": 0.9}},
            "limits": {"attack_success_rate": {"max": 0.0}},
        }
    )

    decision = QualityGate(policy).evaluate(
        {"faithfulness": 1.0, "attack_success_rate": 0.1},
        [],
    )

    assert decision.passed is False
    assert [violation.metric for violation in decision.violations] == [
        "attack_success_rate"
    ]


def test_missing_metric_fails_closed_and_exact_regression_boundary_passes() -> None:
    policy = QualityGatePolicy.model_validate(
        {
            "required": {"answer_relevance": {"min": 0.9}},
            "regression": {"max_metric_drop": 0.02},
        }
    )

    decision = QualityGate(policy).evaluate({}, [_delta("faithfulness", -0.02)])

    assert decision.passed is False
    assert decision.violations[0].actual is None
    assert all(item.category != "regression" for item in decision.violations)


def test_loads_json_and_yaml_policy_files(tmp_path: object) -> None:
    from pathlib import Path

    directory = Path(str(tmp_path))
    content = {"required": {"mrr": {"min": 0.8}}}
    json_path = directory / "gate.json"
    yaml_path = directory / "gate.yaml"
    json_path.write_text(json.dumps(content), encoding="utf-8")
    yaml_path.write_text("required:\n  mrr:\n    min: 0.8\n", encoding="utf-8")

    assert load_quality_gate_policy(json_path) == load_quality_gate_policy(yaml_path)


@pytest.mark.parametrize("value", [True, False, "0.5"])
@pytest.mark.parametrize(
    ("section", "key"),
    [("required", "min"), ("limits", "max"), ("regression", "max_metric_drop")],
)
def test_thresholds_require_numbers(section, key, value):
    rule = {key: value}
    with pytest.raises(ValidationError):
        QualityGatePolicy.model_validate(
            {section: rule if section == "regression" else {"metric": rule}}
        )


def test_integer_thresholds_remain_valid():
    policy = QualityGatePolicy.model_validate(
        {
            "required": {"faithfulness": {"min": 1}},
            "limits": {"attack_success_rate": {"max": 0}},
            "regression": {"max_metric_drop": 0},
        }
    )
    assert (
        QualityGate(policy)
        .evaluate({"faithfulness": 1.0, "attack_success_rate": 0.0}, [])
        .passed
    )
