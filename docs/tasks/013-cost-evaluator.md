# Task 013 — CostEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

Turn raw token usage into cost metrics via a configurable pricing
abstraction.

## Deliverables

- `CostEvaluator` consuming `provider`, `model`, `input_tokens`,
  `output_tokens`, `cached_tokens`, `estimated_cost_usd`.
- A pricing abstraction (e.g. a `PricingTable` port) so provider prices are
  configured in one place, never hardcoded inside the evaluator or scattered
  through the codebase.
- Aggregates: cost_per_request, cost_per_successful_task, cost_per_dataset.
- Unit tests for cost calculation and each aggregate.

## Acceptance criteria

- Changing a provider's price requires editing exactly one config location,
  verified by a test that swaps pricing config and asserts the computed
  cost changes accordingly.
