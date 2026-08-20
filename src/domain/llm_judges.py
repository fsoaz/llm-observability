"""Provider-agnostic contracts for model-based evaluators."""

from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from src.domain.datasets import JsonValue


class JudgeRequest(BaseModel):
    """One structured judgment requested by an evaluator."""

    model_config = ConfigDict(frozen=True)

    instructions: str = Field(min_length=1)
    input: str = Field(min_length=1)
    schema_name: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    output_schema: dict[str, JsonValue]
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)


class JudgeResponse(BaseModel):
    """Structured judgment plus reproducibility and usage metadata."""

    model_config = ConfigDict(frozen=True)

    output: dict[str, JsonValue]
    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)
    request_id: str = Field(min_length=1)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cached_tokens: int = Field(default=0, ge=0)


class LLMJudgeProvider(Protocol):
    """Port used by every model-based evaluator."""

    async def evaluate(self, request: JudgeRequest) -> JudgeResponse: ...
