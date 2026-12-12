# Getting Started

Start the API and database on an isolated development machine.

## Prerequisites

- Fedora with Podman and a Compose provider
- Python 3.12, [uv](https://docs.astral.sh/uv/), Git and curl

## 1. Prepare the checkout

Open the repository root and verify that Podman and its Compose provider
are available.

```bash
podman info
podman compose version
```

## 2. Configure environment

Run the first two [setup commands](../../README.md#getting-started) to create
`.env` if absent and sync the locked dependencies. Verify the target local
database before continuing. Keep credentials out of Git.

## 3. Start services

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

## 4. Initialize and verify

In a second terminal at the repository root, apply migrations to the
local development database. Check process health and a database-backed route.

```bash
uv run --locked alembic upgrade head
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/projects
uv run --locked llmeval --help
```

Health returns `{"status":"ok"}` even if the schema is missing. A fresh
projects list returns `[]`. See [runtime configuration](../context/operations.md#configuration-and-persistence)
before configuring a runner.

## 5. Run tests and checks (local dev)

Run the [development checks](../../README.md#development-checks). The
integration fixture creates a temporary test schema. Enable database tests only with a
[separate disposable database](../standards/testing.md#integration-tests).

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
