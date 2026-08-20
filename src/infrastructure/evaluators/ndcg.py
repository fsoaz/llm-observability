"""Deterministic binary-relevance NDCG@K evaluator."""

from math import log2
from typing import ClassVar, Literal

from src.domain.evaluators import EvaluationCase, EvaluationResult

SupportedK = Literal[1, 3, 5, 10]


class NDCGEvaluator:
    """Measure ranking quality using normalized discounted cumulative gain.

    Binary DCG adds ``1 / log2(rank + 1)`` at each relevant rank, making
    relevant documents near the top worth more. Ideal DCG places every
    expected document first. Dividing DCG by ideal DCG normalizes the result
    to 0–1. Graded relevance is intentionally deferred.
    """

    name = "ndcg"
    version = "1.0.0"
    supported_k: ClassVar[frozenset[int]] = frozenset({1, 3, 5, 10})

    def __init__(self, k: SupportedK) -> None:
        if k not in self.supported_k:
            raise ValueError("k must be one of 1, 3, 5, or 10")
        self.k = k

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        expected = set(case.expected_context_ids)
        seen: set[str] = set()
        dcg = 0.0
        for rank, context_id in enumerate(
            case.retrieved_context_ids[: self.k], start=1
        ):
            if context_id in expected and context_id not in seen:
                dcg += 1.0 / log2(rank + 1)
            seen.add(context_id)
        ideal_relevant_count = min(len(expected), self.k)
        ideal_dcg = sum(
            1.0 / log2(rank + 1)
            for rank in range(1, ideal_relevant_count + 1)
        )
        score = 0.0 if ideal_dcg == 0.0 else dcg / ideal_dcg

        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name=f"ndcg_at_{self.k}",
            score=score,
            passed=score == 1.0,
            details={"k": self.k, "dcg": dcg, "ideal_dcg": ideal_dcg},
        )
