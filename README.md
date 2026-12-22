# llm-observability

A reusable, model-agnostic **LLM Evaluation Platform**: a shared service for
evaluating AI applications against versioned datasets, using pluggable
evaluators, tracked experiments, regression analysis, and release-quality
gates. The first real integration is an existing **Enterprise RAG**
application.

## Getting Started

1. Clone this repository
2. Copy `.env.example` to `.env`
3. Run `docker compose up --build`
4. Run `uv run alembic upgrade head`
5. Verify with `curl localhost:8000/health`

The health endpoint returns:

```json
{"status":"ok"}
```

Run the local checks with:

```bash
uv run pytest
uv run ruff format --check src tests migrations
uv run ruff check .
uv run mypy src
```

GitHub Actions installs the locked dependencies and runs these checks with a
disposable PostgreSQL 17 database. To run the database tests locally, set
`TEST_DATABASE_URL` to an `asyncpg` connection URL for a disposable database
whose name ends in `_test`. Use `postgresql+asyncpg://host:port/name_test`
with an explicit host. An omitted port defaults to 5432 regardless of
`PGPORT`. Query overrides for the host, port, DSN
or database are rejected. The fixture verifies the connected database name
before dropping tables during setup and teardown. Never use a shared database.

To evaluate the sibling Enterprise RAG application, configure
`ENTERPRISE_RAG_BASE_URL` and exactly one of `ENTERPRISE_RAG_BEARER_TOKEN` or
the local-only `ENTERPRISE_RAG_DEV_USER`; see
[`docs/how-to/integrate-an-application.md`](docs/how-to/integrate-an-application.md).

Full walkthrough: [`docs/tutorials/getting-started.md`](docs/tutorials/getting-started.md)

## Project Status

Tasks 001–018 and 020–026 are implemented, including deterministic and
LLM-judge evaluators, baselines, regression comparison, quality gates, and the
`llmeval` CLI. Task 019's real retrieval comparison is complete; its live
generation/judge phase is intentionally pending until `OPENAI_API_KEY` and
`OPENAI_JUDGE_MODEL` are available. No placeholder judge scores are used.

See [`docs/execution/current_task.md`](docs/execution/current_task.md) for the
authoritative active-work state.

## Documentation

Pick the doc type that matches your goal ([Diátaxis](https://diataxis.fr/)):

| Quadrant | Start here |
|---|---|
| **Tutorials** | [`docs/tutorials/getting-started.md`](docs/tutorials/getting-started.md) |
| **How-To** | [`docs/how-to/troubleshooting.md`](docs/how-to/troubleshooting.md) |
| **Reference** | [`docs/reference/glossary.md`](docs/reference/glossary.md) |
| **Explanation** | [`docs/context/product.md`](docs/context/product.md) |

Full index: [`docs/README.md`](docs/README.md)

## For implementers

Internal docs for developers and AI agents building the platform:

- **Active task:** [`docs/execution/current_task.md`](docs/execution/current_task.md)
- **Task specs:** [`docs/tasks/`](docs/tasks/)
- **Working rules:** [`docs/standards/ai_agent_rules.md`](docs/standards/ai_agent_rules.md)
- **Doc standards:** [`docs/standards/documentation.md`](docs/standards/documentation.md)

## Contributing

Work proceeds one task at a time. Before starting:

1. Read [`docs/execution/current_task.md`](docs/execution/current_task.md)
2. Follow [`docs/standards/ai_agent_rules.md`](docs/standards/ai_agent_rules.md)
3. Update docs in the same PR when behavior or workflow changes

## License

Apache License 2.0 — see [`LICENSE`](LICENSE).
