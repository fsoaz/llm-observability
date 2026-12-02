# Repository Guidelines

## Project Structure

The platform evaluates LLM applications through a FastAPI service and the `llmeval` CLI. Put evaluation contracts and domain types in `src/domain/`, and use cases such as run orchestration and regression detection in `src/application/`. Implement evaluators, provider adapters, and database repositories in `src/infrastructure/`. API routes and CLI commands belong in `src/presentation/`.

Keep Alembic revisions in `migrations/versions/`, versioned evaluation datasets in `datasets/`, and contributor-facing reference material in `docs/`.

## Local Development

- Run `uv sync --locked` to install the locked dependencies. CI uses Python 3.12.
- Copy `.env.example` to `.env`, then run `docker compose up --build` to build and start the local stack.
- In another terminal, run `uv run alembic upgrade head` to apply database migrations.
- Run `uv run llmeval --help` to inspect the CLI commands.

## Coding Style

Use four-space indentation, snake_case for modules and functions, and PascalCase for classes. Annotate functions in `src/` to satisfy strict mypy checks. Ruff enforces import ordering and an 88-character line limit. Run the same checks as CI before opening a pull request.

```bash
uv run --locked ruff format --check src tests migrations
uv run --locked ruff check .
uv run --locked mypy src
```

## Testing

Name pytest files `test_*.py` and test functions `test_*`. Put use-case tests in `tests/unit/`, metric tests in `tests/evaluators/`, and dataset checks in `tests/datasets/`. Run a focused suite with `uv run pytest tests/evaluators/` or the full suite with `uv run --locked pytest -ra`. Pytest-asyncio runs async tests automatically. CI has no numeric coverage threshold.

For database integration tests, set `TEST_DATABASE_URL` to a disposable PostgreSQL database using the `postgresql+asyncpg` driver. Its name must contain `_test`. The fixture drops and recreates tables and skips those tests when the variable is unset.

## Commits and Pull Requests

Use a short, action-oriented subject. History includes scoped subjects such as `ci: validate observability changes on GitHub` and plain imperatives such as `Add Apache License 2.0`. In the PR description, explain the behavior change, link any related issue, and list the checks you ran. Pull requests targeting `main` trigger CI, including PostgreSQL integration tests.
