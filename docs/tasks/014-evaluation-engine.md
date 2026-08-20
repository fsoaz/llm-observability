# Task 014 — EvaluationEngine

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 006, Task 007, Task 008–013 (at least one concrete evaluator)

## Goal

Orchestrate: dataset → experiment → (execute or ingest responses) →
`EvaluationCase` construction → run evaluators → persist results.

## Deliverables

- `EvaluationEngine` service per the pseudo-flow in
  [`../context/architecture.md`](../context/architecture.md#evaluation-engine).
- Must not be tightly coupled to one AI application — accept an
  `ApplicationRunner`-style adapter or externally supplied traces (Pull mode
  first; must not block Push mode later).
- Evaluator failure isolation: one evaluator failing must not corrupt or
  abort the entire run — the run should record the failure and continue.
- Unit tests with fake evaluators/runners (no real DB/API); integration
  test running a small dataset through real deterministic evaluators.

## Acceptance criteria

- A test simulating one evaluator raising an exception proves the run still
  completes with the other evaluators' results intact.
