"""OpenAI judge provider contract tests with no real API calls."""

import json

import httpx
import pytest
from pydantic import SecretStr

from src.config import Settings
from src.domain.llm_judges import JudgeRequest, LLMJudgeProvider
from src.infrastructure.llm_providers.openai import (
    OpenAIJudgeContractError,
    OpenAIJudgeProvider,
)


def _request() -> JudgeRequest:
    return JudgeRequest(
        instructions="Judge whether the answer is supported.",
        input="Context: policy\nAnswer: yes",
        schema_name="faithfulness_judgment",
        output_schema={
            "type": "object",
            "properties": {"score": {"type": "number"}},
            "required": ["score"],
            "additionalProperties": False,
        },
    )


@pytest.mark.asyncio
async def test_provider_maps_strict_response_and_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/responses"
        assert request.headers["authorization"] == "Bearer test-key"
        assert json.loads(request.content) == {
            "model": "gpt-test",
            "instructions": "Judge whether the answer is supported.",
            "input": "Context: policy\nAnswer: yes",
            "temperature": 0.0,
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "faithfulness_judgment",
                    "schema": _request().output_schema,
                    "strict": True,
                }
            },
        }
        return httpx.Response(
            200,
            json={
                "id": "resp_123",
                "model": "gpt-test-2026-08-01",
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {"type": "output_text", "text": '{"score":0.75}'}
                        ],
                    }
                ],
                "usage": {
                    "input_tokens": 42,
                    "output_tokens": 8,
                    "input_tokens_details": {"cached_tokens": 10},
                },
            },
        )

    provider = OpenAIJudgeProvider(
        api_key="test-key",
        model="gpt-test",
        transport=httpx.MockTransport(handler),
    )
    provider_port: LLMJudgeProvider = provider

    response = await provider_port.evaluate(_request())

    assert response.output == {"score": 0.75}
    assert response.provider == "openai"
    assert response.model == "gpt-test-2026-08-01"
    assert response.request_id == "resp_123"
    assert response.input_tokens == 42
    assert response.output_tokens == 8
    assert response.cached_tokens == 10


@pytest.mark.asyncio
async def test_provider_rejects_malformed_structured_output() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "id": "resp_bad",
                "model": "gpt-test",
                "output": [
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": "not-json"}],
                    }
                ],
                "usage": {"input_tokens": 1, "output_tokens": 1},
            },
        )

    provider = OpenAIJudgeProvider(
        api_key="test-key",
        model="gpt-test",
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(OpenAIJudgeContractError, match="not valid JSON"):
        await provider.evaluate(_request())


@pytest.mark.parametrize(
    ("api_key", "model"),
    [("", "gpt-test"), ("test-key", "")],
)
def test_provider_requires_credentials_and_model(api_key: str, model: str) -> None:
    with pytest.raises(ValueError):
        OpenAIJudgeProvider(api_key=api_key, model=model)


def test_provider_builds_from_settings_without_exposing_secret() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://test:test@localhost/test",
        openai_api_key=SecretStr("configured-key"),
        openai_judge_model="gpt-test",
    )

    provider = OpenAIJudgeProvider.from_settings(settings)

    assert provider.api_key == "configured-key"
    assert provider.model == "gpt-test"
