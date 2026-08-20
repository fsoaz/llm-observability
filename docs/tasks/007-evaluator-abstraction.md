# Task 007 — Implement evaluator abstraction

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 004, Task 006

## Goal

Introduce the `EvaluationCase`, `EvaluationResult`, and `Evaluator` Protocol
that every concrete evaluator (Tasks 008+) will implement.

## Deliverables

- `EvaluationCase` value object (see
  [`../context/architecture.md`](../context/architecture.md#core-domain-model)
  for the exact fields).
- `EvaluationResult` entity (id, evaluation_run_id, test_case_id,
  evaluator_name, evaluator_version, metric_name, score, passed, details,
  created_at) + migration.
- `Evaluator` Protocol (`name`, `version`, `async def evaluate(case) -> EvaluationResult`).
- A registry mechanism **only if** a concrete second use for one already
  exists at implementation time — do not add one speculatively
  (Principle: no unused abstractions).
- Unit tests for the value objects (validation, defaults).

## Acceptance criteria

- Evaluators depend only on `EvaluationCase` and their own config — never
  on which application produced the case (Principle 2/8).
