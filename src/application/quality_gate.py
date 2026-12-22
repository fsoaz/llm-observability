"""Declarative release quality gate evaluation."""

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from src.application.regression_detector import RegressionDelta


class MinimumRule(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    minimum: float = Field(alias="min", strict=True, allow_inf_nan=False)


class MaximumRule(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    maximum: float = Field(alias="max", strict=True, allow_inf_nan=False)


class RegressionRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_metric_drop: float = Field(
        default=0.0, ge=0.0, strict=True, allow_inf_nan=False
    )


class QualityGatePolicy(BaseModel):
    """Validated YAML/JSON release policy."""

    model_config = ConfigDict(extra="forbid")

    required: dict[str, MinimumRule] = Field(default_factory=dict)
    limits: dict[str, MaximumRule] = Field(default_factory=dict)
    regression: RegressionRule = Field(default_factory=RegressionRule)


@dataclass(frozen=True, slots=True)
class GateViolation:
    metric: str
    actual: float | None
    required: str
    category: Literal["required", "limit", "regression"]


@dataclass(frozen=True, slots=True)
class QualityGateDecision:
    passed: bool
    violations: list[GateViolation]


class QualityGate:
    """Evaluate aggregate metrics and regression deltas against a policy."""

    def __init__(self, policy: QualityGatePolicy) -> None:
        self.policy = policy

    def evaluate(
        self,
        metrics: dict[str, float],
        regressions: list[RegressionDelta],
    ) -> QualityGateDecision:
        violations: list[GateViolation] = []
        for metric, minimum_rule in self.policy.required.items():
            actual = metrics.get(metric)
            if actual is None or actual < minimum_rule.minimum:
                violations.append(
                    GateViolation(
                        metric=metric,
                        actual=actual,
                        required=f">= {minimum_rule.minimum:g}",
                        category="required",
                    )
                )
        for metric, maximum_rule in self.policy.limits.items():
            actual = metrics.get(metric)
            if actual is None or actual > maximum_rule.maximum:
                violations.append(
                    GateViolation(
                        metric=metric,
                        actual=actual,
                        required=f"<= {maximum_rule.maximum:g}",
                        category="limit",
                    )
                )

        allowed_drop = Decimal(str(self.policy.regression.max_metric_drop))
        for delta in regressions:
            if Decimal(str(delta.delta)) < -allowed_drop:
                violations.append(
                    GateViolation(
                        metric=delta.metric,
                        actual=delta.delta,
                        required=f"drop >= -{self.policy.regression.max_metric_drop:g}",
                        category="regression",
                    )
                )
        return QualityGateDecision(passed=not violations, violations=violations)


def load_quality_gate_policy(path: Path) -> QualityGatePolicy:
    """Load a strict policy from a YAML or JSON document."""

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        raise ValueError("invalid YAML or JSON quality gate policy") from None
    if not isinstance(raw, dict):
        raise ValueError("quality gate policy must be an object")
    return QualityGatePolicy.model_validate(raw)
