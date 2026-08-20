# Task 001 — Bootstrap repository

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: —

## Goal

Stand up a minimal, real, working project skeleton: FastAPI app with a
`/health` endpoint, PostgreSQL + Alembic wired (no tables yet), and a full
local dev loop (tests, lint, type-check, Docker Compose). Nothing beyond
that — no domain entities, no evaluators.

## Deliverables

- `pyproject.toml` (managed via `uv`), FastAPI, Pydantic v2, SQLAlchemy 2.x
  (async), asyncpg, Alembic as runtime deps; pytest, pytest-asyncio, httpx,
  Ruff, mypy as dev deps.
- `src/config.py` — `pydantic-settings` `BaseSettings`, env-driven, no
  hardcoded secrets.
- `src/presentation/api/main.py` + `src/presentation/api/routers/health.py`
  — `GET /health`.
- `tests/` with a real async test hitting `/health` via `httpx.AsyncClient`.
- `Dockerfile` (multi-stage, `python:3.12-slim`, `uv`-based) and
  `docker-compose.yml` (api + postgres, healthcheck, named volume) — both
  at repo root, not under `docker/`.
- `alembic.ini` + `migrations/env.py` (async engine setup,
  `target_metadata = None` until the first model exists) + one genuinely
  empty initial revision to prove `alembic upgrade head` works end-to-end.
- `.env.example` (fake dev values only) and `.gitignore`.
- README "Getting Started" section.

## Acceptance criteria

- `docker compose up --build` (podman-compose in the current dev
  environment) starts the API and database successfully.
- `curl localhost:8000/health` returns 200 with a real status payload.
- `uv run pytest`, `uv run ruff check .`, `uv run mypy src` all pass.
- `uv run alembic upgrade head` succeeds against the compose database.
- No secret is committed; `uv.lock` is committed (needed for `--frozen`
  Docker builds).
- No `domain/`, `application/`, or `infrastructure/` folders are
  pre-created — see [`../context/architecture.md`](../context/architecture.md#repository-structure).
- No `.github/workflows/` — CI wiring is out of scope until Milestone 8
  (Section 24: don't wire CI before the local CLI works reliably).
