"""Configurable token-cost evaluation and cost aggregation."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from math import isfinite
from typing import Protocol

from src.domain.datasets import JsonValue
from src.domain.evaluators import EvaluationCase, EvaluationResult

_TOKENS_PER_MILLION = 1_000_000


@dataclass(frozen=True, slots=True)
class ModelPricing:
    """USD rates per million tokens for one provider/model pair."""

    input_per_million_usd: float
    output_per_million_usd: float
    cached_input_per_million_usd: float

    def __post_init__(self) -> None:
        for name, value in (
            ("input_per_million_usd", self.input_per_million_usd),
            ("output_per_million_usd", self.output_per_million_usd),
            ("cached_input_per_million_usd", self.cached_input_per_million_usd),
        ):
            _validated_non_negative_number(value, name=name)


class PricingTable(Protocol):
    """Port supplying token rates without hardcoding them in the evaluator."""

    def get(self, provider: str, model: str) -> ModelPricing: ...


class MappingPricingTable:
    """Pricing table backed by injected provider/model configuration."""

    def __init__(
        self,
        pricing: Mapping[tuple[str, str], ModelPricing],
    ) -> None:
        self._pricing = dict(pricing)

    def get(self, provider: str, model: str) -> ModelPricing:
        try:
            return self._pricing[(provider, model)]
        except KeyError as exc:
            raise ValueError(
                f"no pricing configured for provider '{provider}' model '{model}'"
            ) from exc


@dataclass(frozen=True, slots=True)
class CostAggregates:
    """Dataset-level aggregates derived from per-request costs."""

    cost_per_request: float
    cost_per_successful_task: float
    cost_per_dataset: float


class CostEvaluator:
    """Compute a request's USD cost from usage metadata and injected rates."""

    name = "cost"
    version = "1.0.0"

    def __init__(self, pricing_table: PricingTable) -> None:
        self.pricing_table = pricing_table

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        provider = _required_string(case.metadata, "provider")
        model = _required_string(case.metadata, "model")
        input_tokens = _required_token_count(case.metadata, "input_tokens")
        output_tokens = _required_token_count(case.metadata, "output_tokens")
        cached_tokens = _required_token_count(case.metadata, "cached_tokens")
        if cached_tokens > input_tokens:
            raise ValueError("cached_tokens must not exceed input_tokens")

        pricing = self.pricing_table.get(provider, model)
        uncached_tokens = input_tokens - cached_tokens
        input_cost = (
            uncached_tokens * pricing.input_per_million_usd / _TOKENS_PER_MILLION
        )
        cached_input_cost = (
            cached_tokens
            * pricing.cached_input_per_million_usd
            / _TOKENS_PER_MILLION
        )
        output_cost = (
            output_tokens * pricing.output_per_million_usd / _TOKENS_PER_MILLION
        )
        estimated_cost = _validated_non_negative_number(
            input_cost + cached_input_cost + output_cost,
            name="computed cost",
        )

        details: dict[str, JsonValue] = {
            "provider": provider,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cached_tokens": cached_tokens,
            "input_cost_usd": input_cost,
            "cached_input_cost_usd": cached_input_cost,
            "output_cost_usd": output_cost,
        }
        reported_estimate = case.metadata.get("estimated_cost_usd")
        if reported_estimate is not None:
            details["reported_estimated_cost_usd"] = _validated_non_negative_number(
                reported_estimate,
                name="estimated_cost_usd",
            )

        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="estimated_cost_usd",
            score=estimated_cost,
            passed=True,
            details=details,
        )


def aggregate_cost(
    costs: Iterable[float],
    *,
    successful_tasks: int,
) -> CostAggregates:
    """Aggregate request costs for one dataset execution."""

    samples = [
        _validated_non_negative_number(value, name="cost") for value in costs
    ]
    if not samples:
        raise ValueError("cost aggregation requires at least one request")
    if isinstance(successful_tasks, bool) or not isinstance(successful_tasks, int):
        raise ValueError("successful_tasks must be an integer")
    if successful_tasks <= 0:
        raise ValueError("successful_tasks must be greater than zero")
    if successful_tasks > len(samples):
        raise ValueError("successful_tasks must not exceed request count")

    dataset_cost = sum(samples)
    return CostAggregates(
        cost_per_request=dataset_cost / len(samples),
        cost_per_successful_task=dataset_cost / successful_tasks,
        cost_per_dataset=dataset_cost,
    )


def _required_string(metadata: Mapping[str, JsonValue], name: str) -> str:
    value = metadata.get(name)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _required_token_count(metadata: Mapping[str, JsonValue], name: str) -> int:
    value = metadata.get(name)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _validated_non_negative_number(value: object, *, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    number = float(value)
    if not isfinite(number) or number < 0:
        raise ValueError(f"{name} must be a finite non-negative number")
    return number
