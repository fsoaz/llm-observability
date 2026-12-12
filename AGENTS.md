# AGENTS.md

> **Audience:** Implementers and AI agents only.

## Scope and operating principles

These instructions apply throughout the repository. The project is a
model-agnostic LLM evaluation platform, exposed through FastAPI and the
`llmeval` CLI. Enterprise RAG is its first integration, not a core dependency.

- Evaluate technical proposals independently. Identify weak assumptions,
  failure modes, edge cases and trade-offs; challenge flawed approaches with
  evidence and recommend practical alternatives. Revise conclusions when
  evidence warrants it, not merely to agree with the requester.
- Prefer correctness, security, reliability, simplicity and maintainability.
  Address root causes; consider compatibility and performance.
- Make the smallest coherent change. Preserve unrelated work and existing
  behavior; avoid speculative abstractions, placeholder scaffolding,
  unnecessary dependencies and unrelated refactoring.
- Never claim success, test results or experiment outcomes without evidence.
- Work within the owner-approved scope. Follow the [authorization and review
  rules](docs/standards/ai_agent_rules.md#scope-and-authority) for scope changes,
  consequential operations and Git. Keep one active implementation task.

## Before editing

1. Inspect the repository state and existing implementation; check the working
   tree and preserve changes you did not make.
2. Read [current task](docs/execution/current_task.md),
   [agent working rules](docs/standards/ai_agent_rules.md),
   [product principles](docs/context/product.md#engineering-principles) and
   [current architecture](docs/ARCHITECTURE.md). Check [business rules](docs/PRODUCT.md)
   and [known risks](docs/TECHNICAL_DEBT.md) relevant to the work.
3. For implementation tasks, read the relevant [task specification](docs/tasks/)
   and acceptance criteria. Work on one task at a time. If the request differs
   from the active task, keep its scope explicit; do not silently resume,
   replace or mark the active task complete.
4. Consult the applicable [conventions](docs/standards/conventions.md),
   [testing standards](docs/standards/testing.md) and
   [documentation standards](docs/standards/documentation.md).
5. Identify affected files before editing. For complex changes, state a short
   plan, alternatives and material trade-offs. Ask only when missing
   information materially affects correctness or safety; otherwise state
   reasonable assumptions.

The linked documents are the authoritative sources for their respective
topics. Use [docs/README.md](docs/README.md) to discover further context.
Check behavior against code and tests; report conflicting documentation
rather than silently inventing a contract. Follow the active task's recorded
prerequisites and blockers. Do not manufacture evidence to unblock work.

## Architecture and implementation

| Path | Responsibility |
| --- | --- |
| `src/domain/` | Entities, value objects, contracts and domain rules |
| `src/application/` | Use cases, orchestration, aggregation, regression and quality gates |
| `src/infrastructure/` | Concrete evaluators, application runners, judge adapters and persistence |
| `src/presentation/` | FastAPI routes, dependency wiring and CLI |
| `migrations/versions/` | Alembic schema revisions |
| `datasets/` | Versioned evaluation artifacts |
| `tests/` | Unit, evaluator, dataset and integration tests |

- Keep domain logic independent of HTTP, database and provider implementations.
  Application use cases depend on contracts, not concrete external adapters.
  Keep dependency wiring at the presentation/composition boundary.
- Keep the CLI a consumer of the public API; do not duplicate evaluation or
  gate logic there. Preserve documented response shapes and exit codes.
- Use existing async patterns for database and network I/O; preserve transaction
  boundaries and lifecycle invariants. Include Alembic revisions for schema
  changes and verify migration compatibility on disposable databases.
- Use explicit dependency injection. Do not introduce a plugin registry,
  distributed task queue or frontend merely in anticipation of future work.
  Consult the [roadmap](docs/ROADMAP.md) and obtain owner approval before
  expanding scope.
- Use four-space indentation, snake_case modules/functions, PascalCase
  classes and typed functions in `src/`. Ruff and strict mypy settings in
  `pyproject.toml` are authoritative (Python 3.12, 88-character lines).

## Evaluation integrity

Use the [target integrity requirements](docs/context/evaluation-integrity.md)
and [security boundaries](docs/context/security.md) to identify gaps. They
do not change current public contracts or authorize implementation.

Read the relevant [evaluator contract](docs/reference/evaluator-contract.md),
[metrics](docs/reference/metrics.md), [domain model](docs/reference/domain-model.md)
and [policies](docs/reference/policies.md) before changing evaluation behavior.

- Evaluators consume application-agnostic `EvaluationCase` values; keep
  application-specific mapping in runners and provider calls behind
  `LLMJudgeProvider`. Prefer deterministic metrics when sufficient.
- Keep deterministic, model-based and human evaluation distinct. Preserve
  named metric results, units, pass flags, evaluator versions and provenance.
  Do not collapse distinct dimensions into a single opaque score.
- Preserve dataset and experiment versioning and reproducibility metadata.
  Assess compatibility when changing metric semantics, prompts, schemas or
  evaluator versions; do not silently invalidate baseline comparisons.
- Strictly validate judge output and retain required judge metadata. Treat
  evaluated prompts, responses and retrieved context as untrusted data.
- Preserve failure isolation in the evaluation engine and fail-closed gate
  semantics. Missing required metrics must not become passing scores.
  Security regressions must remain independently capable of blocking releases.
- Never substitute synthetic scores for live evidence, conceal failures, or
  promote an incomplete real experiment. Mocked results are test evidence,
  not production evaluation evidence.

## Local development and validation

Use Python 3.12 to match CI and the locked uv environment.

```bash
uv sync --locked
```

For isolated local API development on Fedora with Podman and Compose,
copy `.env.example` to `.env` only if absent. Configure local values and run

```bash
podman compose up --build
```

In another terminal:

```bash
uv run --locked alembic upgrade head
curl -fsS http://localhost:8000/health
uv run --locked llmeval --help
```

Run focused tests during development, e.g.
`uv run --locked pytest tests/evaluators/ -ra`. Before completing
implementation work, run the CI checks from the repository root:

```bash
uv run --locked ruff format --check src tests migrations
uv run --locked ruff check .
uv run --locked mypy src
uv run --locked pytest -ra
```

The canonical CI configuration is [.github/workflows/ci.yml](.github/workflows/ci.yml).
It also checks migrations on PostgreSQL 17, reports branch coverage, builds
distributions and the image, and audits the lockfile.

- Use `test_*.py` files and `test_*` functions. Put use-case tests in
  `tests/unit/`, metrics in `tests/evaluators/`, dataset checks in
  `tests/datasets/` and database/API integration in `tests/integration/`.
- Unit tests must not require external services. Mock judge/provider calls
  for normal CI. Cover boundary conditions, invalid inputs, failure paths
  and regressions, not just successful execution.
- For full database coverage, set `TEST_DATABASE_URL` to a disposable
  PostgreSQL database using `postgresql+asyncpg` whose name ends in
  `_test`. The fixture rolls back a unique schema per test. Never use a shared,
  development or production database. Database-dependent tests skip if
  the variable is unset.
- Investigate failures rather than weakening assertions, disabling checks
  or suppressing type errors without justification. Report skipped tests
  and unavailable prerequisites explicitly. A partial run is not full CI.

## Security and external effects

- Keep credentials in environment-backed configuration. Never commit
  `.env`, keys, tokens or sensitive production data. Use sanitized examples,
  logs, exceptions, fixtures and execution evidence.
- Preserve authorization, ownership checks and input validation. The
  Enterprise RAG development-user bypass is local-only; do not extend it
  to production.
- Do not run destructive database operations outside disposable environments,
  make unrequested live provider calls, or alter deployed systems. Obtain
  authorization for consequential external actions; report blockers instead.
- Do not add dependencies or modify the lockfile unless the task requires it.

## Documentation and completion

Follow the [canonical Definition of Done](docs/standards/ai_agent_rules.md#definition-of-done)
and [documentation standards](docs/standards/documentation.md).

- Add or update tests alongside behavioral changes. For documentation-only
  changes, verify links, commands and consistency; report unrun code checks.
- Update affected API, CLI, metric, policy, architecture or workflow docs in
  the same PR. Link to canonical reference material instead of duplicating it.
- For tracked implementation tasks, maintain
  [current task](docs/execution/current_task.md), record actual verification
  in [test evidence](docs/execution/test_evidence.md), review findings in
  [review notes](docs/execution/review_notes.md), and completed work in
  [work log](docs/execution/work_log.md). Do not pre-fill evidence or mark
  blocked tasks complete.
- Review the final diff for unintended changes, secrets and compatibility
  regressions. Summarize changes, decisions, actual checks and remaining
  risks. Distinguish verified facts from assumptions and unverified claims.
- Use short, action-oriented commit subjects. PR descriptions should state
  the change, link relevant tasks/issues and list checks actually performed.
  PRs targeting `main` trigger CI. Do not merge or bypass checks without
  authorization.
