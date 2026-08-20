"""Deterministic Mean Reciprocal Rank evaluator."""

from src.domain.evaluators import EvaluationCase, EvaluationResult


class MRREvaluator:
    """Score the reciprocal rank of the first relevant retrieved document."""

    name = "mrr"
    version = "1.0.0"

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        expected = set(case.expected_context_ids)
        first_relevant_rank: int | None = None

        for rank, context_id in enumerate(case.retrieved_context_ids, start=1):
            if context_id in expected:
                first_relevant_rank = rank
                break

        score = 0.0 if first_relevant_rank is None else 1.0 / first_relevant_rank
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="mrr",
            score=score,
            passed=score > 0.0,
            details={"first_relevant_rank": first_relevant_rank},
        )
