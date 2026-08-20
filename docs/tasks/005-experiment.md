# Task 005 — Implement Experiment

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 002

## Goal

Represent one evaluated configuration of a project's AI application (model,
prompt version, retrieval config, etc.) so runs can be compared against
each other later.

## Deliverables

- `Experiment` entity (id, project_id, name, configuration JSON,
  git_commit, prompt_version, model, created_at).
- Repository, use cases, API
  (`POST/GET /projects/{project_id}/experiments`,
  `GET /experiments/{experiment_id}`).
- Migration for the `experiments` table.
- Unit + integration tests.

## Acceptance criteria

- `configuration` stores an arbitrary JSON blob (e.g. retrieval top_k,
  reranker, generation model/temperature, prompt_version) without the
  schema needing to know about specific evaluators.
