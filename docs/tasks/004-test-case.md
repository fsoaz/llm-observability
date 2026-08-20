# Task 004 — Implement TestCase

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 003

## Goal

One evaluation scenario within a dataset.

## Deliverables

- `TestCase` supporting: input, expected output, expected context IDs,
  tags, metadata (fields align with `EvaluationCase` — see
  [`../context/architecture.md`](../context/architecture.md#core-domain-model)).
- Single-case creation (`POST /datasets/{dataset_id}/cases`) and bulk import
  (`POST /datasets/{dataset_id}/cases/bulk`).
- `GET /datasets/{dataset_id}/cases`.
- Migration for the `test_cases` table (tags persisted, e.g. as a JSON
  array or a normalized tag table — decide at implementation time).
- Unit tests for validation; integration tests for single + bulk creation.

## Acceptance criteria

- Bulk import of many cases in one request works and is tested.
- Tags are queryable/filterable at the API level (at minimum returned in
  list responses).
