# Task 002 — Implement Project domain

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 001

## Goal

Register the first real domain entity — `Project`, the thing being
evaluated (e.g. `enterprise-rag`) — end to end: entity, persistence, use
case, API.

## Deliverables

- `Project` entity (id, name, slug, description, created_at, updated_at).
- Repository interface (port) + SQLAlchemy model + Postgres repository
  implementation.
- `create_project` use case.
- `POST /projects`, `GET /projects`, `GET /projects/{project_id}` endpoints.
- Alembic migration for the `projects` table.
- Unit tests for the use case; integration tests for the repository and API.

## Acceptance criteria

- A project can be created and retrieved through the API, backed by a real
  Postgres table via a tested repository.
- This is the first task that introduces `domain/`, `application/`,
  `infrastructure/` folders — only the pieces `Project` actually needs, not
  a full pre-built tree for other entities.
