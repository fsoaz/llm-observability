# Task 003 — Implement Dataset

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 002

## Goal

A versioned collection of evaluation cases, scoped to a project.

## Deliverables

- `Dataset` entity (id, project_id, name, version, description, created_at,
  metadata) with immutability rules: a dataset used in an official baseline
  run cannot be mutated — changes must create a new version.
- Repository, use cases (create/list/get), API endpoints
  (`POST/GET /projects/{project_id}/datasets`, `GET /datasets/{dataset_id}`).
- Migration for the `datasets` table.
- Unit tests for immutability enforcement; integration tests for
  persistence and API.

## Acceptance criteria

- Datasets are versioned and creating a new version never mutates a
  version already referenced by a baseline run.
- See [`../context/architecture.md`](../context/architecture.md#core-domain-model)
  for the full field reference.
