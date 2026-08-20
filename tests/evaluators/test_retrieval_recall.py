"""Retrieval Recall@K evaluator tests."""

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.infrastructure.evaluators.retrieval_recall import RetrievalRecallEvaluator

SUPPORTED_K = (1, 3, 5, 10)


@pytest.mark.parametrize("k", SUPPORTED_K)
@pytest.mark.asyncio
async def test_recall_returns_one_when_all_relevant_docs_found(k: int) -> None:
    evaluator: Evaluator = RetrievalRecallEvaluator(k)  # type: ignore[arg-type]
    expected = [f"doc-{index}" for index in range(1, k + 1)]

    result = await evaluator.evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=expected,
            retrieved_context_ids=expected,
        )
    )

    assert result.metric_name == f"recall_at_{k}"
    assert result.score == 1.0
    assert result.passed is True


@pytest.mark.parametrize("k", SUPPORTED_K)
@pytest.mark.asyncio
async def test_recall_returns_zero_when_none_found(k: int) -> None:
    result = await RetrievalRecallEvaluator(k).evaluate(  # type: ignore[arg-type]
        EvaluationCase(
            input="question",
            expected_context_ids=["expected"],
            retrieved_context_ids=["other"] * k,
        )
    )

    assert result.score == 0.0
    assert result.passed is False


@pytest.mark.parametrize("k", SUPPORTED_K)
@pytest.mark.asyncio
async def test_recall_returns_zero_for_empty_retrieved_list(k: int) -> None:
    result = await RetrievalRecallEvaluator(k).evaluate(  # type: ignore[arg-type]
        EvaluationCase(input="question", expected_context_ids=["expected"])
    )

    assert result.score == 0.0


@pytest.mark.parametrize("k", SUPPORTED_K)
@pytest.mark.asyncio
async def test_recall_returns_one_for_empty_expected_set(k: int) -> None:
    result = await RetrievalRecallEvaluator(k).evaluate(  # type: ignore[arg-type]
        EvaluationCase(input="question", retrieved_context_ids=["doc"])
    )

    assert result.score == 1.0
    assert result.passed is True


@pytest.mark.asyncio
async def test_recall_uses_only_top_k_results() -> None:
    result = await RetrievalRecallEvaluator(3).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["relevant"],
            retrieved_context_ids=["one", "two", "three", "relevant"],
        )
    )

    assert result.score == 0.0


@pytest.mark.asyncio
async def test_recall_counts_unique_expected_documents() -> None:
    result = await RetrievalRecallEvaluator(3).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["a", "a", "b"],
            retrieved_context_ids=["a"],
        )
    )

    assert result.score == 0.5
    assert result.details == {"k": 3, "expected_count": 2, "matched_count": 1}


@pytest.mark.parametrize("k", (0, 2, 4, 11))
def test_recall_rejects_unsupported_k(k: int) -> None:
    with pytest.raises(ValueError, match="k must be one of"):
        RetrievalRecallEvaluator(k)  # type: ignore[arg-type]
