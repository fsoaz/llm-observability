# Architecture rationale and integration boundaries

## Stack

See the [current architecture and execution path](../ARCHITECTURE.md)
and [operating model](operations.md). Keep the single codebase while it
meets measured workload and isolation requirements.

Domain rules stay independent of HTTP, persistence and providers. Application
use cases depend on typed contracts. Presentation wires controlled implementations
explicitly. OpenAI is the implemented judge behind `LLMJudgeProvider`. Additional
providers, an independent Python distribution and dynamic plugins require
demonstrated use cases. Keep consumer behavior in adapters.

## High-level architecture

Keep the HTTP contract primary and the CLI a consumer. Keep each domain rule
in one place. See [evaluation integrity](evaluation-integrity.md) for the
target boundaries between execution, measurement, comparison and policy.

## Repository structure

```text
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

Introduce modules only as their responsibilities emerge. See the
[working rules](../standards/ai_agent_rules.md#hard-constraints).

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

The API checks that experiment and dataset belong to the same project.
The configured runner receives the case alone. Registering an experiment does
not change the runner's model or strategy. The default runner and evaluator
suite are shared across requests.

Implemented in Task 014 for Pull mode. `ApplicationRunner.execute(test_case)`
returns an application-agnostic `ApplicationExecution` containing generated,
retrieval, tool-call, structured-output, and runtime-metadata fields. The engine
starts a pending run, executes every case, persists each evaluator result, and
then completes the run with application-execution success/failure counts.

Evaluator exceptions are isolated and persisted as evaluator-specific failed
results containing only the exception type; later evaluators and cases still
run. Runner exceptions fail only their case and are returned in the engine
report. The HTTP response exposes the run counts. On fatal errors inside its
execution loop the engine attempts to save a failed status and propagates the
error. Persistence failure or interruption can leave an unfinished run.

## Application integration modes

Pull is implemented. The intended hybrid model lets an adapter request
permitted parameters and observe externally controlled configuration.
Prefer consumer-owned HTTP contracts tied to each execution. Operators
configure [approved integrations](security.md#integrations-and-data).

Future offline replay would evaluate preserved observations in a new linked
record. Policy reassessment would reuse compatible measurements. Re-execution
calls the application again. Defer Push ingestion until a consumer needs it,
preserving who executed the application and what evidence was actually supplied.

Task 017 implements Pull mode for Enterprise RAG over its real HTTP API. The
adapter submits non-streaming chat requests, reads the authoritative persisted
query, and maps answer, retrieved chunk IDs/citation text, measured total
latency, model/token/cached-token usage, reported cost, groundedness, and
citation coverage into `ApplicationExecution`. Authentication is either a real
Bearer token or the upstream application's explicit local-only `X-Dev-User`
bypass; exactly one is required. No retrieval or generation logic is copied.
