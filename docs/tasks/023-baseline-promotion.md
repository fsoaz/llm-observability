# Task 023 — Baseline promotion

> **Audience:** Implementers and AI agents only.

Status: done
Depends on: Task 015, Task 019

## Goal

Allow a completed evaluation run to become a project's approved baseline.

## Deliverables

- `Baseline` entity (id, project_id, evaluation_run_id, created_at,
  created_by) + migration.
- `promote_baseline` use case; `POST /projects/{project_id}/baseline`,
  `GET /projects/{project_id}/baseline`.
- Enforce one active baseline per project for now (promoting a new one
  replaces the old, don't build multi-baseline support speculatively).
- Unit + integration tests, including promoting over an existing baseline.

## Acceptance criteria

- Only a `completed` `EvaluationRun` can be promoted — attempting to
  promote a `pending`/`running`/`failed` run is rejected and tested.

## Execution note

Promotion behavior is verified with deterministic test-only completed runs.
Task 019's real Enterprise RAG run remains unpromoted while live judge
credentials are unavailable; no mocked score is treated as an approved
portfolio baseline.
