"""Evaluator value-object and protocol tests."""

import pytest
from pydantic import ValidationError

from src.domain.evaluators import EvaluationCase, EvaluationResult, Evaluator


class StubEvaluator:
    name = "stub"
    version = "1.0.0"

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="stub_score",
            score=1.0,
            passed=True,
            details={"input": case.input},
        )


def test_evaluation_case_defaults_are_isolated() -> None:
    first = EvaluationCase(input="first")
    second = EvaluationCase(input="second")
    first.expected_context_ids.append("doc-1")

    assert second.expected_context_ids == []
    assert second.metadata == {}


def test_evaluation_case_rejects_empty_input() -> None:
    with pytest.raises(ValidationError):
        EvaluationCase(input="")


def test_evaluation_result_defaults_persistence_ids_and_details() -> None:
    result = EvaluationResult(
        evaluator_name="recall",
        evaluator_version="1.0.0",
        metric_name="recall_at_5",
        score=0.8,
        passed=True,
    )
    assert result.id is None
    assert result.evaluation_run_id is None
    assert result.test_case_id is None
    assert result.details == {}
    assert result.created_at.tzinfo is not None


@pytest.mark.asyncio
async def test_evaluator_protocol_uses_only_evaluation_case() -> None:
    evaluator: Evaluator = StubEvaluator()
    result = await evaluator.evaluate(EvaluationCase(input="question"))

    assert result.metric_name == "stub_score"
    assert result.details == {"input": "question"}
