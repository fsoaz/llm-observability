# Getting Started

Take the project from zero to a running API and database in under 10 minutes.

## Prerequisites

- Docker or Podman with Compose (`docker compose` or `podman compose`)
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

The fake development defaults work locally. Use different credentials for
any non-local environment.

## 3. Start services

```bash
docker compose up --build
```

On systems using Podman:

```bash
podman compose up --build
```

Compose publishes the API and PostgreSQL on IPv4 loopback. Host-side Alembic
uses the database port, while the API connects internally to `postgres:5432`.
Other processes on the host can reach both ports, so protect database credentials.
Shared deployments require restricted ingress, authenticated access and transport
protection appropriate to the network. On Docker Engine versions before 28.0.0,
peers on the same network segment may reach localhost publications. See the
[Docker port-publishing documentation](https://docs.docker.com/engine/network/port-publishing/).

Wait until the API and PostgreSQL containers report healthy.

## 4. Verify the health endpoint

In a second terminal:

```bash
curl localhost:8000/health
```

Expected: HTTP 200 with this payload:

```json
{"status":"ok"}
```

## 5. Run tests and checks (local dev)

Install the locked dependencies and run the checks:

```bash
uv sync --locked
uv run pytest
uv run ruff check .
uv run mypy src
```

With PostgreSQL running, apply database migrations:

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
