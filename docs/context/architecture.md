# Architecture

## Stack

**Backend:** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic,
PostgreSQL, asyncpg.

**Async execution:** synchronous execution / FastAPI `BackgroundTasks`
initially. A distributed task queue (Redis + ARQ/Dramatiq/Celery) is
explicitly deferred — do not introduce one before it's needed.

**AI integrations:** adapters for OpenAI, Anthropic, and Gemini behind a
single `LLMJudgeProvider` interface. Only one provider needs a real
implementation initially (see [`../tasks/020-llm-provider-abstraction.md`](../tasks/020-llm-provider-abstraction.md)).

**Evaluation libraries:** Ragas is an optional adapter, never a core
architectural dependency — native evaluators must always remain possible
without it.

**Observability:** Python logging, structured JSON logs, OpenTelemetry-ready
interfaces (no vendor lock-in at the interface level).

**Development:** Docker, Docker Compose, pytest, pytest-asyncio, Ruff, mypy,
GitHub Actions (added later — see [`roadmap.md`](roadmap.md) Milestone 8/CI
notes).

**Frontend:** not required for the MVP. Next.js + TypeScript later, only
after backend evaluation workflows are stable (Milestone 12).

## High-level architecture

```
AI Applications
     |
     v
Evaluation API
     |
     +-----------------------------+
     |                             |
     v                             v
Evaluation Engine             Dataset Service
     |                             |
     +-------------+---------------+
                   |
                   v
              Evaluators
                   |
      +------------+------------+
      |            |            |
      v            v            v
Deterministic   LLM Judge     Human
Evaluators      Evaluators    Evaluation
      |
      v
Evaluation Results
      |
      v
Regression Analysis
      |
      v
Quality Gates
```

**Future integration** (CI gate, Milestone 8/Section 24 — do not build before
the local CLI works reliably):

```
GitHub Pull Request → LLM Eval CLI → Evaluation Platform
                                            |
                                Baseline vs Candidate
                                    /            \
                                 PASS           FAIL
                                   |               |
                                 Merge           Block
```

## Repository structure

```
src/
  domain/            entities, evaluator protocol/types, value objects, exceptions
  application/        use_cases, services (engine, regression, gate, cost), ports
  infrastructure/    persistence (Postgres), evaluators (concrete impls), llm adapters, telemetry
  presentation/       api (FastAPI routes), cli
tests/
  unit/ integration/ evaluators/ fixtures/
migrations/           Alembic
docker/ docs/
pyproject.toml docker-compose.yml Dockerfile README.md
```

**Deliberate deviation from a literal upfront build-out:** these layered
folders (`domain/`, `application/`, `infrastructure/`) are created
incrementally, task by task, as real code needs them — not pre-scaffolded
with empty placeholder files. See
[`../standards/ai_agent_rules.md`](../standards/ai_agent_rules.md) ("no
placeholder sprawl, no unused abstractions"). `Dockerfile` and
`docker-compose.yml` live at the repo root (siblings of `docker/`, not
inside it) — `docker/` is reserved for auxiliary docker assets (init
scripts, etc.) added only when something concrete belongs there.

## Core domain model

Entities, status transitions, and the `EvaluationCase` shape are documented
in [`../reference/domain-model.md`](../reference/domain-model.md).

## Evaluator contract

The evaluator protocol, categories (deterministic, model-based, human), and
judge metadata requirements are documented in
[`../reference/evaluator-contract.md`](../reference/evaluator-contract.md).

Evaluators never know which application generated the response — they
operate only on the `EvaluationCase` and their own configuration. This is
what keeps the platform model- and application-agnostic.

## Evaluation engine

Responsibilities: receive dataset + experiment configuration → execute or
ingest application responses → build `EvaluationCase` objects → run selected
evaluators → persist individual results → aggregate → mark the run
completed or failed. The engine must not be tightly coupled to one AI
application — see integration modes below.

## Application integration modes

- **Pull mode** (implement first, for Enterprise RAG): the platform invokes
  an `ApplicationRunner` adapter — `async def execute(test_case) -> ApplicationExecution`.
- **Push mode** (future, for external applications): the application calls
  `POST /evaluation-runs/{id}/cases` itself.

The architecture must not prevent adding Push mode later even though Pull
mode ships first.
