# Task 015 — Full evaluation API

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 014

## Goal

Expose the evaluation engine over the API: create a run, execute it, check
status, fetch results.

## Deliverables

- `POST /evaluation-runs`, `GET /evaluation-runs/{run_id}`,
  `GET /evaluation-runs/{run_id}/results` (see
  [`../standards/api_rules.md`](../standards/api_rules.md)).
- Wires the API layer to `EvaluationEngine` via a use case
  (`run_evaluation.py`).
- Integration tests covering the full create → execute → fetch-results
  flow through the API.

## Acceptance criteria

- Full deterministic evaluation (Milestone 2 evaluators) can be triggered
  end-to-end through the API alone, with results retrievable afterward.
