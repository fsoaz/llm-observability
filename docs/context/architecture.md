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
GitHub Actions (`.github/workflows/ci.yml` — formatting, linting, strict
typing, and PostgreSQL 17 integration tests).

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

**Downstream CI gate** (enabled by the Milestone 8 `llmeval` CLI):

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
.github/workflows/    CI validation workflow (ci.yml)
datasets/             versioned evaluation datasets (enterprise-rag-regression-v1.json)
src/
  domain/             entities, evaluator protocol/types, value objects, exceptions
  application/        use_cases, services (engine, aggregation, regression, gate), ports
  infrastructure/     persistence (Postgres), evaluators (concrete impls), llm adapters, application runners
  presentation/       api (FastAPI routes), cli
tests/
  unit/ integration/ evaluators/ datasets/
migrations/           Alembic
docs/                 Diátaxis documentation, task specs, execution logs
pyproject.toml docker-compose.yml Dockerfile LICENSE README.md
```

**Deliberate deviation from a literal upfront build-out:** these layered
folders (`domain/`, `application/`, `infrastructure/`) were created
incrementally, task by task, as real code needed them — not pre-scaffolded
with empty placeholder files. See
[`../standards/ai_agent_rules.md`](../standards/ai_agent_rules.md) ("no
placeholder sprawl, no unused abstractions"). `Dockerfile` and
`docker-compose.yml` live at the repo root.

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

Implemented in Task 014 for Pull mode. `ApplicationRunner.execute(test_case)`
returns an application-agnostic `ApplicationExecution` containing generated,
retrieval, tool-call, structured-output, and runtime-metadata fields. The engine
starts a pending run, executes every case, persists each evaluator result, and
then completes the run with application-execution success/failure counts.

Evaluator exceptions are isolated and persisted as evaluator-specific failed
results containing only the exception type; later evaluators and cases still
run. Runner exceptions fail only their case and are returned in the engine
report. Fatal orchestration or persistence failures transition the run itself
to `failed` and propagate. Because response shaping is separate from execution,
future Push mode can supply the same `ApplicationExecution` values without
changing evaluator contracts.

## Application integration modes

- **Pull mode** (implement first, for Enterprise RAG): the platform invokes
  an `ApplicationRunner` adapter — `async def execute(test_case) -> ApplicationExecution`.
- **Push mode** (future, for external applications): the application calls
  `POST /evaluation-runs/{id}/cases` itself.

Task 017 implements Pull mode for Enterprise RAG over its real HTTP API. The
adapter submits non-streaming chat requests, reads the authoritative persisted
query, and maps answer, retrieved chunk IDs/citation text, measured total
latency, model/token/cached-token usage, reported cost, groundedness, and
citation coverage into `ApplicationExecution`. Authentication is either a real
Bearer token or the upstream application's explicit local-only `X-Dev-User`
bypass; exactly one is required. No retrieval or generation logic is copied.

The architecture must not prevent adding Push mode later even though Pull
mode ships first.
