"""Binary NDCG@K evaluator tests with hand-computed vectors."""

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.infrastructure.evaluators.ndcg import NDCGEvaluator


@pytest.mark.parametrize("k", (1, 3, 5, 10))
@pytest.mark.asyncio
async def test_ndcg_returns_one_for_perfect_ranking(k: int) -> None:
    expected = [f"doc-{index}" for index in range(k)]
    evaluator: Evaluator = NDCGEvaluator(k)  # type: ignore[arg-type]

    result = await evaluator.evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=expected,
            retrieved_context_ids=expected,
        )
    )

    assert result.score == 1.0
    assert result.passed is True
    assert result.metric_name == f"ndcg_at_{k}"


@pytest.mark.asyncio
async def test_ndcg_matches_hand_computed_partial_vector() -> None:
    # Relevant ranks 1 and 3: DCG=1+1/2=1.5.
    # Ideal ranks 1 and 2: IDCG=1+1/log2(3)=1.6309297536.
    result = await NDCGEvaluator(3).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["a", "b"],
            retrieved_context_ids=["a", "x", "b"],
        )
    )

    assert result.score == pytest.approx(0.9197207891)
    assert result.passed is False


@pytest.mark.asyncio
async def test_ndcg_matches_second_hand_computed_vector() -> None:
    # Relevant ranks 2 and 4: DCG=1/log2(3)+1/log2(5)=1.0616063116.
    # Ideal ranks 1 and 2: IDCG=1.6309297536.
    result = await NDCGEvaluator(5).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["a", "b"],
            retrieved_context_ids=["x", "a", "y", "b", "z"],
        )
    )

    assert result.score == pytest.approx(0.6509209298)


@pytest.mark.asyncio
async def test_ndcg_returns_zero_for_worst_case_ranking() -> None:
    result = await NDCGEvaluator(3).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["relevant"],
            retrieved_context_ids=["a", "b", "c", "relevant"],
        )
    )

    assert result.score == 0.0
    assert result.passed is False


@pytest.mark.asyncio
async def test_ndcg_does_not_count_duplicate_retrieved_documents_twice() -> None:
    result = await NDCGEvaluator(3).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=["a", "b"],
            retrieved_context_ids=["a", "a", "b"],
        )
    )

    assert result.score == pytest.approx(1.5 / 1.6309297536)


@pytest.mark.parametrize(
    ("expected", "retrieved"),
    [([], ["doc"]), (["doc"], []), ([], [])],
)
@pytest.mark.asyncio
async def test_ndcg_returns_zero_for_empty_relevance_or_ranking(
    expected: list[str],
    retrieved: list[str],
) -> None:
    result = await NDCGEvaluator(3).evaluate(
        EvaluationCase(
            input="question",
            expected_context_ids=expected,
            retrieved_context_ids=retrieved,
        )
    )

    assert result.score == 0.0


@pytest.mark.parametrize("k", (0, 2, 4, 11))
def test_ndcg_rejects_unsupported_k(k: int) -> None:
    with pytest.raises(ValueError, match="k must be one of"):
        NDCGEvaluator(k)  # type: ignore[arg-type]
