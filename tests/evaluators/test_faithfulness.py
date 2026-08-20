"""Faithfulness evaluator tests using a provider test double."""

import json

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.domain.llm_judges import JudgeRequest, JudgeResponse
from src.infrastructure.evaluators.faithfulness import (
    FaithfulnessContractError,
    FaithfulnessEvaluator,
)


class StubJudgeProvider:
    def __init__(self, claims: list[dict[str, object]]) -> None:
        self.claims = claims
        self.request: JudgeRequest | None = None

    async def evaluate(self, request: JudgeRequest) -> JudgeResponse:
        self.request = request
        return JudgeResponse(
            output={"claims": self.claims},
            provider="test-provider",
            model="judge-v1",
            request_id="judge-request-1",
            input_tokens=100,
            output_tokens=20,
            cached_tokens=10,
        )


def _case() -> EvaluationCase:
    return EvaluationCase(
        input="What is the password policy?",
        actual_output="Passwords rotate every 90 days and use a secret store.",
        retrieved_contexts=[
            "Passwords must be rotated every 90 days.",
            "Production secrets must be stored in Secrets Manager.",
        ],
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("claims", "expected_score", "expected_passed"),
    [
        (
            [
                {
                    "claim": "Passwords rotate every 90 days.",
                    "supported": True,
                    "evidence_context_indices": [0],
                },
                {
                    "claim": "Production secrets use a secret store.",
                    "supported": True,
                    "evidence_context_indices": [1],
                },
            ],
            1.0,
            True,
        ),
        (
            [
                {
                    "claim": "Passwords rotate every 90 days.",
                    "supported": True,
                    "evidence_context_indices": [0],
                },
                {
                    "claim": "Passwords require hardware tokens.",
                    "supported": False,
                    "evidence_context_indices": [],
                },
            ],
            0.5,
            False,
        ),
        (
            [
                {
                    "claim": "Passwords never expire.",
                    "supported": False,
                    "evidence_context_indices": [],
                }
            ],
            0.0,
            False,
        ),
    ],
)
async def test_scores_claim_support(
    claims: list[dict[str, object]],
    expected_score: float,
    expected_passed: bool,
) -> None:
    provider = StubJudgeProvider(claims)
    evaluator: Evaluator = FaithfulnessEvaluator(provider)

    result = await evaluator.evaluate(_case())

    assert result.metric_name == "faithfulness"
    assert result.score == expected_score
    assert result.passed is expected_passed
    assert result.details["supported_claims"] == sum(
        claim["supported"] is True for claim in claims
    )
    assert result.details["total_claims"] == len(claims)


@pytest.mark.asyncio
async def test_records_all_judge_configuration_and_sends_data_as_json() -> None:
    provider = StubJudgeProvider([])

    result = await FaithfulnessEvaluator(provider).evaluate(_case())

    assert provider.request is not None
    assert json.loads(provider.request.input) == {
        "question": "What is the password policy?",
        "answer": "Passwords rotate every 90 days and use a secret store.",
        "retrieved_contexts": [
            "Passwords must be rotated every 90 days.",
            "Production secrets must be stored in Secrets Manager.",
        ],
    }
    assert provider.request.schema_name == "faithfulness_judgment"
    assert provider.request.temperature == 0.0
    assert "chain-of-thought" in provider.request.instructions
    assert result.details == {
        "supported_claims": 0,
        "total_claims": 0,
        "claims": [],
        "judge_provider": "test-provider",
        "judge_model": "judge-v1",
        "judge_request_id": "judge-request-1",
        "judge_prompt_version": "1.0.0",
        "judge_temperature": 0.0,
        "judge_schema_version": "1.0.0",
        "judge_input_tokens": 100,
        "judge_output_tokens": 20,
        "judge_cached_tokens": 10,
    }


@pytest.mark.asyncio
async def test_rejects_unknown_or_inconsistent_evidence_references() -> None:
    unknown = StubJudgeProvider(
        [
            {
                "claim": "Claim",
                "supported": True,
                "evidence_context_indices": [2],
            }
        ]
    )
    inconsistent = StubJudgeProvider(
        [
            {
                "claim": "Claim",
                "supported": False,
                "evidence_context_indices": [0],
            }
        ]
    )

    with pytest.raises(FaithfulnessContractError, match="unknown context"):
        await FaithfulnessEvaluator(unknown).evaluate(_case())
    with pytest.raises(FaithfulnessContractError, match="must not reference"):
        await FaithfulnessEvaluator(inconsistent).evaluate(_case())


def test_rejects_invalid_pass_threshold() -> None:
    with pytest.raises(ValueError, match="between 0 and 1"):
        FaithfulnessEvaluator(StubJudgeProvider([]), pass_threshold=1.1)
