# llm-observability

Evaluate AI applications against versioned datasets, compare experiments
and investigate regressions through FastAPI and the `llmeval` CLI.
Enterprise RAG is the first independent consumer. Gate results are
[advisory](docs/reference/policies.md#current-limitations).

## Getting Started

The primary development environment is Fedora with Podman, Compose,
Python 3.12, uv and curl. Docker Desktop is unnecessary. Run from the
repository root on an isolated machine. The API has no built-in caller
authentication. Review [security prerequisites](docs/context/security.md)
before remote access or external provider calls.

```bash
test -e .env || cp .env.example .env
uv sync --locked
podman compose up --build
```

Once PostgreSQL is healthy, verify `DATABASE_URL` points to your intended local
development database. In a second terminal initialize it and check the API.

```bash
uv run --locked alembic upgrade head
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/projects
uv run --locked llmeval --help
```

Health returns `{"status":"ok"}`. The projects request also checks database
access. Interactive API docs are available at `http://127.0.0.1:8000/docs`.

## Run an evaluation

The default Compose stack starts the API and database without forwarding
Enterprise RAG or OpenAI settings. Configure an [approved application runner](docs/how-to/integrate-an-application.md)
in the API process before submitting a run. Live integrations can incur charges.
Use the [API](docs/reference/api.md) to create a project, dataset, cases and
experiment. Follow the [first evaluation](docs/tutorials/first-evaluation.md)
and [baseline walkthrough](docs/tutorials/baseline-and-gate.md) with their
returned IDs. The [CLI](docs/reference/cli.md) supports `run`, `compare` and `gate`.

## Development checks

Leave `TEST_DATABASE_URL` unset unless you verified a separate disposable
PostgreSQL database ending in `_test`. The [fixture](docs/standards/testing.md#integration-tests)
creates a transaction-local test schema and rolls it back.
Database tests skip when unset. [CI](.github/workflows/ci.yml) supplies PostgreSQL 17.

```bash
uv run --locked ruff format --check src tests migrations
uv run --locked ruff check .
uv run --locked mypy src
uv run --locked pytest -ra
```

CI also checks Alembic initialization and schema drift on its disposable
service, reports branch coverage, builds Python distributions and the API
image, and audits locked dependencies. See the [original baseline](docs/TECHNICAL_BASELINE.md)
and [subsequent verification](docs/execution/test_evidence.md#baseline-remediation).

## Project Status

Tasks 001–018 and 020–026 are implemented, including deterministic and
LLM-judge evaluators, baselines, regression comparison, quality gates, and the
`llmeval` CLI. Task 019's real retrieval comparison is complete; its live
generation/judge phase is intentionally pending until `OPENAI_API_KEY` and
`OPENAI_JUDGE_MODEL` are available. No placeholder judge scores are used.

The [retrieval report](docs/execution/experiments/019-retrieval-phase.md)
records no improvement on this small corpus. See the [current task](docs/execution/current_task.md)
for the recorded blocker.

## Documentation

- [Product and business rules](docs/PRODUCT.md)
- [Architecture and data flow](docs/ARCHITECTURE.md)
- [Roadmap and open decisions](docs/ROADMAP.md)
- [Technical debt and remediation priorities](docs/TECHNICAL_DEBT.md)
- [Tutorials, guides, reference and standards](docs/README.md)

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
