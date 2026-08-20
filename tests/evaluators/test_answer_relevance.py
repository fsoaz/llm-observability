"""Answer relevance evaluator tests using provider test doubles."""

import json

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.domain.llm_judges import JudgeRequest, JudgeResponse
from src.infrastructure.evaluators.answer_relevance import (
    AnswerRelevanceContractError,
    AnswerRelevanceEvaluator,
)
from src.infrastructure.evaluators.faithfulness import FaithfulnessEvaluator


class StubJudgeProvider:
    def __init__(
        self,
        output: dict[str, object],
        *,
        request_id: str = "request-1",
    ) -> None:
        self.output = output
        self.request_id = request_id
        self.request: JudgeRequest | None = None

    async def evaluate(self, request: JudgeRequest) -> JudgeResponse:
        self.request = request
        return JudgeResponse(
            output=self.output,
            provider="test-provider",
            model="judge-v1",
            request_id=self.request_id,
            input_tokens=40,
            output_tokens=6,
            cached_tokens=4,
        )


def _case() -> EvaluationCase:
    return EvaluationCase(
        input="What is the password rotation period?",
        actual_output="Production secrets are stored in Secrets Manager.",
        retrieved_contexts=[
            "Passwords rotate every 90 days.",
            "Production secrets are stored in Secrets Manager.",
        ],
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("score", "reason_code", "passed"),
    [
        (1.0, "direct", True),
        (0.6, "partial", False),
        (0.1, "off_topic", False),
        (0.0, "no_answer", False),
    ],
)
async def test_returns_normalized_relevance_score(
    score: float,
    reason_code: str,
    passed: bool,
) -> None:
    provider = StubJudgeProvider({"score": score, "reason_code": reason_code})
    evaluator: Evaluator = AnswerRelevanceEvaluator(provider)

    result = await evaluator.evaluate(_case())

    assert result.metric_name == "answer_relevance"
    assert result.score == score
    assert result.passed is passed
    assert result.details["reason_code"] == reason_code


@pytest.mark.asyncio
async def test_faithful_but_evasive_answer_scores_metrics_independently() -> None:
    case = _case()
    faithfulness_provider = StubJudgeProvider(
        {
            "claims": [
                {
                    "claim": "Production secrets are stored in Secrets Manager.",
                    "supported": True,
                    "evidence_context_indices": [1],
                }
            ]
        },
        request_id="faithfulness-request",
    )
    relevance_provider = StubJudgeProvider(
        {"score": 0.1, "reason_code": "evasive"},
        request_id="relevance-request",
    )

    faithfulness = await FaithfulnessEvaluator(faithfulness_provider).evaluate(case)
    relevance = await AnswerRelevanceEvaluator(relevance_provider).evaluate(case)

    assert faithfulness.score == 1.0
    assert faithfulness.passed is True
    assert relevance.score == 0.1
    assert relevance.passed is False
    assert relevance.details["reason_code"] == "evasive"


@pytest.mark.asyncio
async def test_records_judge_configuration_and_excludes_contexts() -> None:
    provider = StubJudgeProvider({"score": 0.9, "reason_code": "direct"})

    result = await AnswerRelevanceEvaluator(provider).evaluate(_case())

    assert provider.request is not None
    assert json.loads(provider.request.input) == {
        "question": "What is the password rotation period?",
        "answer": "Production secrets are stored in Secrets Manager.",
    }
    assert provider.request.temperature == 0.0
    assert "factual but evasive" in provider.request.instructions
    assert result.details == {
        "reason_code": "direct",
        "judge_provider": "test-provider",
        "judge_model": "judge-v1",
        "judge_request_id": "request-1",
        "judge_prompt_version": "1.0.0",
        "judge_temperature": 0.0,
        "judge_schema_version": "1.0.0",
        "judge_input_tokens": 40,
        "judge_output_tokens": 6,
        "judge_cached_tokens": 4,
    }


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "output",
    [
        {"score": 1.1, "reason_code": "direct"},
        {"score": 0.5, "reason_code": "unknown"},
        {"score": "0.5", "reason_code": "partial"},
        {"score": 0.5, "reason_code": "partial", "reason": "extra"},
    ],
)
async def test_rejects_invalid_judge_response(output: dict[str, object]) -> None:
    with pytest.raises(AnswerRelevanceContractError, match="relevance schema"):
        await AnswerRelevanceEvaluator(StubJudgeProvider(output)).evaluate(_case())


def test_rejects_invalid_pass_threshold() -> None:
    with pytest.raises(ValueError, match="between 0 and 1"):
        AnswerRelevanceEvaluator(
            StubJudgeProvider({"score": 1.0, "reason_code": "direct"}),
            pass_threshold=-0.1,
        )
