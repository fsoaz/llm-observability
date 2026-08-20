"""Deterministic retrieval Recall@K evaluator."""

from typing import ClassVar, Literal

from src.domain.evaluators import EvaluationCase, EvaluationResult

SupportedK = Literal[1, 3, 5, 10]


class RetrievalRecallEvaluator:
    """Measure the fraction of expected document IDs retrieved in the top K."""

    name = "retrieval_recall"
    version = "1.0.0"
    supported_k: ClassVar[frozenset[int]] = frozenset({1, 3, 5, 10})

    def __init__(self, k: SupportedK) -> None:
        if k not in self.supported_k:
            raise ValueError("k must be one of 1, 3, 5, or 10")
        self.k = k

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        expected = set(case.expected_context_ids)
        retrieved = set(case.retrieved_context_ids[: self.k])
        matched = expected & retrieved
        score = 1.0 if not expected else len(matched) / len(expected)

        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name=f"recall_at_{self.k}",
            score=score,
            passed=score == 1.0,
            details={
                "k": self.k,
                "expected_count": len(expected),
                "matched_count": len(matched),
            },
        )
