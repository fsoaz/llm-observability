# Troubleshooting

Common failures when setting up the local development environment.

Review logs locally and remove sensitive information before sharing.

## Compose fails to start

**Symptoms:** `podman compose up` exits immediately or containers restart
in a loop.

**Checks:**

1. Confirm Podman is running:
   ```bash
   podman info
   ```
2. Check for port conflicts on 8000 (API) and 5432 (PostgreSQL):
   ```bash
   ss -tlnp | grep -E '8000|5432'
   ```
3. Inspect container logs:
   ```bash
   podman compose logs api
   podman compose logs postgres
   ```

**Fix:** Stop conflicting services or change the published ports in
`docker-compose.yml`.

## Health endpoint returns connection refused

**Symptoms:** `curl localhost:8000/health` fails with "Connection refused."

**Checks:**

1. Confirm the API container is running:
   ```bash
   podman compose ps
   ```
2. Wait for the healthcheck to pass — the API may still be starting.
3. Verify you are hitting the correct published host and port in `docker-compose.yml`.

**Fix:** Rebuild if the image is stale:
```bash
podman compose up --build
```

## Alembic migration fails

**Symptoms:** `uv run --locked alembic upgrade head` errors with a database
connection or revision failure.

**Checks:**

1. Confirm PostgreSQL is reachable (same host/port/credentials as `.env`).
2. Ensure the database container is healthy before running migrations.
3. Check for a partial migration state:
   ```bash
   uv run --locked alembic current
   ```

Check the target and failing revision before taking corrective action.
Removing volumes destroys data. Only recreate an explicitly authorized,
verified disposable environment. Preserve designated evidence first.

## Related

- Getting started: [`../tutorials/getting-started.md`](../tutorials/getting-started.md)
- Task spec: [`../tasks/001-bootstrap-repository.md`](../tasks/001-bootstrap-repository.md)
