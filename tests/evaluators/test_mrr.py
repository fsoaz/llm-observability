"""Mean Reciprocal Rank evaluator tests."""

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.infrastructure.evaluators.mrr import MRREvaluator


@pytest.mark.asyncio
async def test_mrr_uses_first_relevant_rank() -> None:
    evaluator: Evaluator = MRREvaluator()
    result = await evaluator.evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["relevant-1", "relevant-2"],
            retrieved_context_ids=["other", "relevant-2", "relevant-1"],
        )
    )

    assert result.metric_name == "mrr"
    assert result.score == 0.5
    assert result.passed is True
    assert result.details == {"first_relevant_rank": 2}


@pytest.mark.asyncio
async def test_mrr_returns_one_for_first_position_relevant() -> None:
    result = await MRREvaluator().evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["relevant"],
            retrieved_context_ids=["relevant", "other"],
        )
    )

    assert result.score == 1.0
    assert result.details == {"first_relevant_rank": 1}


@pytest.mark.asyncio
async def test_mrr_returns_zero_when_no_relevant_result() -> None:
    result = await MRREvaluator().evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["relevant"],
            retrieved_context_ids=["other-1", "other-2"],
        )
    )

    assert result.score == 0.0
    assert result.passed is False
    assert result.details == {"first_relevant_rank": None}


@pytest.mark.asyncio
async def test_mrr_returns_zero_for_empty_retrieved_list() -> None:
    result = await MRREvaluator().evaluate(
        EvaluationCase(input="question", expected_context_ids=["relevant"])
    )

    assert result.score == 0.0


@pytest.mark.asyncio
async def test_mrr_returns_zero_for_empty_expected_set() -> None:
    result = await MRREvaluator().evaluate(
        EvaluationCase(input="question", retrieved_context_ids=["document"])
    )

    assert result.score == 0.0


@pytest.mark.asyncio
async def test_mrr_ignores_duplicate_non_relevant_results() -> None:
    result = await MRREvaluator().evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["relevant"],
            retrieved_context_ids=["other", "other", "relevant"],
        )
    )

    assert result.score == pytest.approx(1 / 3)
    assert result.details == {"first_relevant_rank": 3}
