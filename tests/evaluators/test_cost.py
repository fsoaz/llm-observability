"""Cost evaluator and aggregation tests."""

import pytest

from src.domain.evaluators import EvaluationCase, Evaluator
from src.infrastructure.evaluators.cost import (
    CostEvaluator,
    MappingPricingTable,
    ModelPricing,
    aggregate_cost,
)


def _case(**overrides: object) -> EvaluationCase:
    metadata: dict[str, object] = {
        "provider": "example",
        "model": "model-1",
        "input_tokens": 1_000_000,
        "output_tokens": 500_000,
        "cached_tokens": 200_000,
    }
    metadata.update(overrides)
    return EvaluationCase(input="question", metadata=metadata)  # type: ignore[arg-type]


def _pricing(
    *,
    input_rate: float = 1.0,
    output_rate: float = 2.0,
    cached_rate: float = 0.5,
) -> MappingPricingTable:
    return MappingPricingTable(
        {
            ("example", "model-1"): ModelPricing(
                input_per_million_usd=input_rate,
                output_per_million_usd=output_rate,
                cached_input_per_million_usd=cached_rate,
            )
        }
    )


@pytest.mark.asyncio
async def test_cost_evaluator_calculates_uncached_cached_and_output_cost() -> None:
    evaluator: Evaluator = CostEvaluator(_pricing())

    result = await evaluator.evaluate(_case(estimated_cost_usd=2.0))

    assert result.evaluator_name == "cost"
    assert result.evaluator_version == "1.0.0"
    assert result.metric_name == "estimated_cost_usd"
    assert result.score == pytest.approx(1.9)
    assert result.passed is True
    assert result.details == {
        "provider": "example",
        "model": "model-1",
        "input_tokens": 1_000_000,
        "output_tokens": 500_000,
        "cached_tokens": 200_000,
        "input_cost_usd": pytest.approx(0.8),
        "cached_input_cost_usd": pytest.approx(0.1),
        "output_cost_usd": pytest.approx(1.0),
        "reported_estimated_cost_usd": 2.0,
    }


@pytest.mark.asyncio
async def test_swapping_pricing_config_changes_computed_cost() -> None:
    original = await CostEvaluator(_pricing(input_rate=1.0)).evaluate(_case())
    changed = await CostEvaluator(_pricing(input_rate=3.0)).evaluate(_case())

    assert original.score == pytest.approx(1.9)
    assert changed.score == pytest.approx(3.5)


@pytest.mark.asyncio
async def test_cost_evaluator_rejects_unknown_provider_model_price() -> None:
    with pytest.raises(ValueError, match="no pricing configured"):
        await CostEvaluator(MappingPricingTable({})).evaluate(_case())


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("provider", "", "provider must be a non-empty string"),
        ("model", None, "model must be a non-empty string"),
        ("input_tokens", -1, "input_tokens must be a non-negative integer"),
        ("output_tokens", 1.5, "output_tokens must be a non-negative integer"),
        ("cached_tokens", True, "cached_tokens must be a non-negative integer"),
        (
            "estimated_cost_usd",
            float("inf"),
            "estimated_cost_usd must be a finite non-negative number",
        ),
    ],
)
@pytest.mark.asyncio
async def test_cost_evaluator_rejects_invalid_usage(
    field: str,
    value: object,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        await CostEvaluator(_pricing()).evaluate(_case(**{field: value}))


@pytest.mark.asyncio
async def test_cost_evaluator_rejects_cached_tokens_above_input() -> None:
    with pytest.raises(ValueError, match="must not exceed"):
        await CostEvaluator(_pricing()).evaluate(
            _case(input_tokens=10, cached_tokens=11)
        )


@pytest.mark.parametrize("rate", (-1.0, float("inf")))
def test_model_pricing_rejects_invalid_rate(rate: float) -> None:
    with pytest.raises(ValueError, match="finite non-negative"):
        ModelPricing(
            input_per_million_usd=rate,
            output_per_million_usd=1.0,
            cached_input_per_million_usd=0.5,
        )


def test_cost_aggregation_calculates_each_required_aggregate() -> None:
    aggregates = aggregate_cost([0.10, 0.20, 0.30, 0.40], successful_tasks=2)

    assert aggregates.cost_per_request == pytest.approx(0.25)
    assert aggregates.cost_per_successful_task == pytest.approx(0.50)
    assert aggregates.cost_per_dataset == pytest.approx(1.00)


@pytest.mark.parametrize(
    ("costs", "successful_tasks", "message"),
    [
        ([], 1, "at least one request"),
        ([1.0], 0, "greater than zero"),
        ([1.0], 2, "must not exceed request count"),
        ([-1.0], 1, "finite non-negative"),
    ],
)
def test_cost_aggregation_rejects_invalid_inputs(
    costs: list[float],
    successful_tasks: int,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        aggregate_cost(costs, successful_tasks=successful_tasks)
