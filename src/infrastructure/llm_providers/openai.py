"""OpenAI Responses API adapter for structured evaluator judgments."""

import json
from typing import Literal

import httpx
from pydantic import BaseModel, Field, ValidationError

from src.config import Settings
from src.domain.llm_judges import JudgeRequest, JudgeResponse


class OpenAIJudgeContractError(ValueError):
    """Raised when OpenAI returns an incomplete or invalid judge response."""


class _InputTokenDetails(BaseModel):
    cached_tokens: int = Field(default=0, ge=0)


class _Usage(BaseModel):
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    input_tokens_details: _InputTokenDetails = Field(
        default_factory=_InputTokenDetails
    )


class _OutputText(BaseModel):
    type: Literal["output_text"]
    text: str


class _Message(BaseModel):
    type: Literal["message"]
    content: list[_OutputText]


class _Response(BaseModel):
    id: str = Field(min_length=1)
    model: str = Field(min_length=1)
    output: list[_Message]
    usage: _Usage


class OpenAIJudgeProvider:
    """Produce strict JSON judgments through OpenAI's Responses API."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str = "https://api.openai.com/v1",
        timeout_seconds: float = 60.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        if not api_key.strip():
            raise ValueError("api_key must not be empty")
        if not model.strip():
            raise ValueError("model must not be empty")
        if not base_url.strip():
            raise ValueError("base_url must not be empty")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    @classmethod
    def from_settings(cls, settings: Settings) -> "OpenAIJudgeProvider":
        """Build a provider from environment-backed settings."""

        if settings.openai_api_key is None or settings.openai_judge_model is None:
            raise ValueError("OPENAI_API_KEY and OPENAI_JUDGE_MODEL are required")
        return cls(
            api_key=settings.openai_api_key.get_secret_value(),
            model=settings.openai_judge_model,
            base_url=settings.openai_base_url,
            timeout_seconds=settings.openai_timeout_seconds,
        )

    async def evaluate(self, request: JudgeRequest) -> JudgeResponse:
        async with httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=self.timeout_seconds,
            transport=self.transport,
        ) as client:
            http_response = await client.post(
                "/responses",
                json={
                    "model": self.model,
                    "instructions": request.instructions,
                    "input": request.input,
                    "temperature": request.temperature,
                    "text": {
                        "format": {
                            "type": "json_schema",
                            "name": request.schema_name,
                            "schema": request.output_schema,
                            "strict": True,
                        }
                    },
                },
            )
            http_response.raise_for_status()

        response = self._validate_response(http_response.json())
        texts = [part.text for message in response.output for part in message.content]
        if len(texts) != 1:
            raise OpenAIJudgeContractError(
                "OpenAI response must contain exactly one output_text part"
            )
        try:
            output = json.loads(texts[0])
        except json.JSONDecodeError as exc:
            raise OpenAIJudgeContractError(
                "OpenAI output_text is not valid JSON"
            ) from exc
        if not isinstance(output, dict):
            raise OpenAIJudgeContractError("OpenAI structured output must be an object")

        return JudgeResponse(
            output=output,
            provider="openai",
            model=response.model,
            request_id=response.id,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            cached_tokens=response.usage.input_tokens_details.cached_tokens,
        )

    @staticmethod
    def _validate_response(value: object) -> _Response:
        try:
            return _Response.model_validate(value)
        except ValidationError as exc:
            raise OpenAIJudgeContractError(
                "OpenAI response does not match the judge provider contract"
            ) from exc
