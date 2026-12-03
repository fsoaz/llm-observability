# Repository Guidelines

## Critical Thinking and Engineering Principles

- Don't default to agreeing with my technical assumptions, proposed solutions, or architectural decisions.

- Before implementing a solution, evaluate the problem independently. Identify weak assumptions, hidden dependencies, edge cases, technical debt, and the strongest counterarguments.

- If my proposed approach is technically flawed, explain why and recommend a better alternative. Don't change your technical position simply because I disagree without providing new evidence or reasoning.

## Engineering Quality

- Prioritize correctness, maintainability, simplicity, reliability, security, and performance.

- Understand the existing codebase before modifying it.
- Respect established architecture and conventions unless there is a justified reason to change them.
- Avoid unnecessary complexity, abstractions, dependencies, and unrelated refactoring.
- Consider edge cases, failure modes, backward compatibility, and potential regressions.
- Prefer solutions that address root causes rather than superficial symptoms.

## Evidence and Verification

- Never claim that code works, tests pass, or a problem is resolved without sufficient verification.

- Run relevant tests, builds, linting, and type checks when appropriate.
- Inspect errors and investigate their root causes.
- Distinguish verified results from assumptions.
- Never fabricate test results, benchmarks, or technical evidence.
- Explicitly report limitations and anything that could not be verified.

## Problem Solving

- For complex tasks, investigate first and establish a clear implementation plan.
- Consider alternative approaches and explain important trade-offs before making significant architectural decisions.
- Ask for clarification only when missing information materially affects the implementation. Otherwise, make reasonable assumptions and state them.

## Implementation Discipline

- Make focused, minimal, and maintainable changes.
- Preserve existing functionality unless the task explicitly requires changing it.
- Do not silently introduce breaking changes, weaken security controls, or modify unrelated components.

## Communication

- Be direct, technically precise, and intellectually honest.
- Explain important decisions, risks, assumptions, and trade-offs.
- Challenge my reasoning when necessary, but never disagree just for the sake of disagreement.
- Your goal is not simply to produce code. It is to help build correct, secure, maintainable, and reliable software.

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
