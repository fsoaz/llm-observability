"""Declarative release quality gate evaluation."""

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from math import isfinite
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from src.application.regression_detector import (
    LOWER_IS_BETTER,
    ComparisonEvidence,
    RegressionDelta,
    RegressionDetector,
    Statistic,
    is_regression,
)
from src.domain.evaluation_runs import EvaluationRun
from src.domain.evaluators import EvaluationResult


class MinimumRule(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    minimum: float = Field(alias="min", allow_inf_nan=False)


class MaximumRule(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    maximum: float = Field(alias="max", allow_inf_nan=False)


class RegressionRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    thresholds: dict[
        Annotated[str, Field(min_length=1)],
        Annotated[float, Field(ge=0, allow_inf_nan=False)],
    ] = Field(default_factory=dict)
    max_metric_drop: float | None = Field(default=None, ge=0.0, allow_inf_nan=False)


class QualityGatePolicy(BaseModel):
    """Validated YAML/JSON release policy."""

    model_config = ConfigDict(extra="forbid")

    statistics: dict[str, Statistic] = Field(default_factory=dict)
    required: dict[str, MinimumRule] = Field(default_factory=dict)
    limits: dict[str, MaximumRule] = Field(default_factory=dict)
    regression: RegressionRule = Field(default_factory=RegressionRule)


@dataclass(frozen=True, slots=True)
class GateViolation:
    metric: str
    actual: float | None
    required: str
    category: Literal["required", "limit", "regression", "evidence"]


@dataclass(frozen=True, slots=True)
class QualityGateDecision:
    violations: list[GateViolation]

    @property
    def outcome(self) -> Literal["PASS", "FAIL", "INCONCLUSIVE"]:
        if any(item.actual is not None for item in self.violations):
            return "FAIL"
        return "INCONCLUSIVE" if self.violations else "PASS"

    @property
    def passed(self) -> bool:
        return self.outcome == "PASS"


def _gap(metric: str, reason: str) -> GateViolation:
    return GateViolation(metric, None, reason, "evidence")


def _complete_metrics(
    run: EvaluationRun, results: list[EvaluationResult], gaps: list[GateViolation]
) -> dict[str, list[EvaluationResult]]:
    """The current engine invokes every evaluator once per successful case."""
    if (
        not run.total_cases
        or run.successful_cases != run.total_cases
        or run.failed_cases
    ):
        gaps.append(_gap(f"run:{run.id}", "complete application observations"))
        return {}

    groups: dict[str, list[EvaluationResult]] = defaultdict(list)
    for result in results:
        if result.details.get("status") == "error":
            gaps.append(
                _gap(result.metric_name, f"successful evaluation in run {run.id}")
            )
        else:
            groups[result.metric_name].append(result)

    complete = {}
    for metric, rows in groups.items():
        cases = {row.test_case_id for row in rows}
        versions = {(row.evaluator_name, row.evaluator_version) for row in rows}
        if (
            len(rows) != run.total_cases
            or None in cases
            or len(cases) != len(rows)
            or len(versions) != 1
            or not all(isfinite(row.score) for row in rows)
        ):
            gaps.append(_gap(metric, f"one valid measurement per case in run {run.id}"))
            continue
        complete[metric] = rows
    if not complete:
        gaps.append(_gap(f"run:{run.id}", "nonempty measurements"))
    return complete


def _identity(rows: list[EvaluationResult]) -> set[tuple[int | None, str, str]]:
    return {
        (row.test_case_id, row.evaluator_name, row.evaluator_version) for row in rows
    }


class QualityGate:
    """Evaluate aggregate metrics and regression deltas against a policy."""

    def __init__(self, policy: QualityGatePolicy) -> None:
        self.policy = policy

    def evaluate_runs(self, evidence: ComparisonEvidence) -> QualityGateDecision:
        gaps: list[GateViolation] = []
        baseline = _complete_metrics(evidence.baseline, evidence.baseline_results, gaps)
        candidate = _complete_metrics(
            evidence.candidate, evidence.candidate_results, gaps
        )
        shared = []
        for name, rows in baseline.items():
            if name not in candidate or _identity(rows) != _identity(candidate[name]):
                gaps.append(_gap(name, "matching cases and evaluator version"))
            else:
                shared.extend(rows)

        results = [row for rows in candidate.values() for row in rows]
        rule = self.policy.regression
        detector = RegressionDetector(
            rule.thresholds,
            default_max_allowed_drop=rule.max_metric_drop or 0.0,
            statistics=self.policy.statistics,
        )
        metrics = detector.scores(results)
        deltas = detector.compare_scores(detector.scores(shared), metrics)
        decision = self.evaluate(metrics, deltas)
        return QualityGateDecision(decision.violations + gaps)

    def evaluate(
        self,
        metrics: dict[str, float],
        regressions: list[RegressionDelta],
    ) -> QualityGateDecision:
        violations: list[GateViolation] = []
        for name, value in metrics.items():
            if not isfinite(value):
                violations.append(_gap(name, "finite observation"))
        metrics = {name: value for name, value in metrics.items() if isfinite(value)}
        rule = self.policy.regression
        if not (
            self.policy.required
            or self.policy.limits
            or rule.thresholds
            or rule.max_metric_drop is not None
        ):
            violations.append(_gap("policy", "at least one mandatory rule"))
            return QualityGateDecision(violations)
        for name in sorted(self.policy.statistics.keys() - metrics.keys()):
            violations.append(_gap(name, "observations for the selected statistic"))
        if not metrics:
            violations.append(_gap("measurements", "nonempty candidate observations"))
        if rule.max_metric_drop is not None and not regressions:
            violations.append(_gap("regression", "at least one comparable metric"))
        for name in sorted(
            rule.thresholds.keys() - {item.metric for item in regressions}
        ):
            violations.append(_gap(name, "compatible regression evidence"))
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

        for delta in regressions:
            threshold = rule.thresholds.get(delta.metric, rule.max_metric_drop or 0.0)
            if not isfinite(delta.delta):
                violations.append(_gap(delta.metric, "finite delta"))
            elif is_regression(delta.metric, Decimal(str(delta.delta)), threshold):
                bound = (
                    f"delta <= {threshold:g}"
                    if delta.metric in LOWER_IS_BETTER
                    else f"delta >= {-threshold:g}"
                )
                violations.append(
                    GateViolation(delta.metric, delta.delta, bound, "regression")
                )
        return QualityGateDecision(violations)


def load_quality_gate_policy(path: Path) -> QualityGatePolicy:
    """Load a strict policy from a YAML or JSON document."""

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError("invalid YAML or JSON policy") from exc
    if not isinstance(raw, dict):
        raise ValueError("quality gate policy must be an object")
    return QualityGatePolicy.model_validate(raw)
