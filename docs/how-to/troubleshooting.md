# Troubleshooting

Common failures when setting up the local development environment.

> **Note:** Commands and fixes below match the Task 001 spec.
> [VERIFY] Confirm against actual behavior after Task 001 lands.

## Docker Compose fails to start

**Symptoms:** `docker compose up` exits immediately or containers restart
in a loop.

**Checks:**

1. Confirm Docker/Podman is running:
   ```bash
   docker info
   ```
2. Check for port conflicts on 8000 (API) and 5432 (PostgreSQL):
   ```bash
   ss -tlnp | grep -E '8000|5432'
   ```
3. Inspect container logs:
   ```bash
   docker compose logs api
   docker compose logs postgres
   ```

**Fix:** Stop conflicting services or change ports in `.env` and
`docker-compose.yml`.

## Health endpoint returns connection refused

**Symptoms:** `curl localhost:8000/health` fails with "Connection refused."

**Checks:**

1. Confirm the API container is running:
   ```bash
   docker compose ps
   ```
2. Wait for the healthcheck to pass — the API may still be starting.
3. Verify you are hitting the correct host/port from `.env`.

**Fix:** Rebuild if the image is stale:
```bash
docker compose up --build
```

## Alembic migration fails

**Symptoms:** `uv run alembic upgrade head` errors with a database
connection or revision failure.

**Checks:**

1. Confirm PostgreSQL is reachable (same host/port/credentials as `.env`).
2. Ensure the database container is healthy before running migrations.
3. Check for a partial migration state:
   ```bash
   uv run alembic current
   ```

**Fix:** For a clean local dev database, reset the Postgres volume and
re-run:
```bash
docker compose down -v
docker compose up --build
uv run alembic upgrade head
```

> **Warning:** `docker compose down -v` deletes local database data. Use
> only in development.

## Related

- Getting started: [`../tutorials/getting-started.md`](../tutorials/getting-started.md)
- Task spec: [`../tasks/001-bootstrap-repository.md`](../tasks/001-bootstrap-repository.md)
