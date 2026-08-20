# Task 006 — Implement EvaluationRun

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 003, Task 005

## Goal

Represent one execution of a dataset against an experiment, with a proper
lifecycle.

## Deliverables

- `EvaluationRun` entity (id, experiment_id, dataset_id, status,
  started_at, completed_at, total/successful/failed_cases, metadata).
- Status lifecycle: `pending → running → completed | failed | cancelled`.
- Repository, use cases, migration for the `evaluation_runs` table.
- Unit tests for lifecycle transitions (e.g. cannot go from `completed`
  back to `running`); integration tests for persistence.

## Acceptance criteria

- Invalid status transitions are rejected at the domain layer, not just by
  convention.
