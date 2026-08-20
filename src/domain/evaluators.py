"""Application-agnostic evaluator contracts and values."""

from datetime import UTC, datetime
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from src.domain.datasets import JsonValue


class EvaluationCase(BaseModel):
    """All inputs an evaluator may inspect for one case."""

    model_config = ConfigDict(frozen=True)

    input: str = Field(min_length=1)
    expected_output: str | None = None
    actual_output: str | None = None
    expected_context_ids: list[str] = Field(default_factory=list)
    retrieved_context_ids: list[str] = Field(default_factory=list)
    retrieved_contexts: list[str] = Field(default_factory=list)
    expected_tool_calls: list[dict[str, JsonValue]] = Field(default_factory=list)
    actual_tool_calls: list[dict[str, JsonValue]] = Field(default_factory=list)
    structured_output: dict[str, JsonValue] | None = None
    expected_metadata: dict[str, JsonValue] = Field(default_factory=dict)
    metadata: dict[str, JsonValue] = Field(default_factory=dict)


class EvaluationResult(BaseModel):
    """One named metric produced by one evaluator."""

    model_config = ConfigDict(frozen=True)

    evaluator_name: str = Field(min_length=1, max_length=255)
    evaluator_version: str = Field(min_length=1, max_length=255)
    metric_name: str = Field(min_length=1, max_length=255)
    score: float
    passed: bool
    details: dict[str, JsonValue] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    id: int | None = None
    evaluation_run_id: int | None = None
    test_case_id: int | None = None


class Evaluator(Protocol):
    """Contract implemented by every deterministic or model-based evaluator."""

    name: str
    version: str

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult: ...


class EvaluationResultRepository(Protocol):
    """Persistence contract for individual evaluator results."""

    async def create(self, result: EvaluationResult) -> EvaluationResult: ...

    async def list_by_run(self, run_id: int) -> list[EvaluationResult]: ...
