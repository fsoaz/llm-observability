# Getting Started

Take the project from zero to a running API and database in under 10 minutes.

> **Note:** This tutorial completes when [Task 001](../tasks/001-bootstrap-repository.md)
> is implemented. Commands below match the Task 001 spec.
> [VERIFY] Run and confirm after Task 001 lands.

## Prerequisites

- Docker or Podman with Compose (`docker compose` or `podman-compose`)
- Python 3.12+ and [`uv`](https://docs.astral.sh/uv/) (for local dev without Docker)
- Git

## 1. Clone the repository

```bash
git clone <repository-url>
cd llm-observability
```

## 2. Configure environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` only if you need non-default ports or database settings. The
defaults work for local development.

## 3. Start services

```bash
docker compose up --build
```

On systems using Podman:

```bash
podman-compose up --build
```

Wait until the API and PostgreSQL containers report healthy.

## 4. Verify the health endpoint

In a second terminal:

```bash
curl localhost:8000/health
```

Expected: HTTP 200 with a JSON status payload.

## 5. Run tests and checks (local dev)

With services running, or against a test database:

```bash
uv run pytest
uv run ruff check .
uv run mypy src
```

Apply database migrations:

```bash
uv run alembic upgrade head
```

## What you have now

- FastAPI app with `GET /health`
- PostgreSQL wired through SQLAlchemy and Alembic
- A working local dev loop (test, lint, type-check, migrate)

## Next steps

- Read [`../context/product.md`](../context/product.md) for what the platform
  evaluates.
- Check [`../execution/current_task.md`](../execution/current_task.md) for
  the active implementation task.
- If something fails, see [`../how-to/troubleshooting.md`](../how-to/troubleshooting.md).

## Related

- Task spec: [`../tasks/001-bootstrap-repository.md`](../tasks/001-bootstrap-repository.md)
- Architecture: [`../context/architecture.md`](../context/architecture.md)
