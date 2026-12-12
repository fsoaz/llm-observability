# Current architecture

The platform runs as a modular monolith. FastAPI handles HTTP requests,
SQLAlchemy and asyncpg persist data in PostgreSQL, and Alembic manages the
[schema](../migrations/versions/). The CLI calls the API. Even though the
I/O is asynchronous, run submission waits for sequential execution.

## Module boundaries

| Module | Responsibility |
|---|---|
| [Domain](../src/domain/) | Entities, lifecycle transitions, evaluator, judge and repository contracts |
| [Application](../src/application/) | Use cases, execution, aggregation, comparison and policy rules |
| [Infrastructure](../src/infrastructure/) | SQLAlchemy repositories, consumer runners, concrete evaluators and the OpenAI adapter |
| [Presentation](../src/presentation/) | FastAPI routing, dependency wiring, request and response types, HTTP CLI |

## Trace a run

1. [FastAPI](../src/presentation/api/main.py) accepts an injected runner and
   evaluators. The [run router](../src/presentation/api/routers/evaluation_runs.py)
   can instead build a shared Enterprise RAG configuration from [settings](../src/config.py).
   Without execution dependencies the POST returns 503.
2. [Run creation](../src/application/evaluation_runs.py) checks that the selected
   experiment and dataset belong to the same project and creates a pending run.
   A registered experiment describes intent. The application runner receives a
   case, with no experiment argument.
3. The [engine](../src/application/evaluation_engine.py) starts the run and loads
   dataset cases. The [Enterprise RAG adapter](../src/infrastructure/application_runners/enterprise_rag.py)
   sends a non-streaming chat request, reads the persisted query and returns
   normalized output, retrieved IDs, available citation text and runtime metadata.
4. The engine builds an `EvaluationCase` and invokes each evaluator.
   Model-based evaluators call an injected [judge](../src/domain/llm_judges.py).
   The [result repository](../src/infrastructure/persistence/evaluation_result_repository.py)
   commits individual results. The engine stores final application execution counts.
   See [failure handling](context/architecture.md#evaluation-engine).
5. On request, [aggregation](../src/application/aggregation.py) groups persisted
   scores by metric name. [Comparison](../src/application/regression_detector.py)
   checks project, dataset, run status and active baseline. The router passes
   both runs and observations to the [gate](../src/application/quality_gate.py)
   for coverage checks, statistic selection and direction-aware assessment.
   The decision is returned to the caller without a separate assessment record.

## Stored relationships

```mermaid
erDiagram
    projects ||--o{ datasets : owns
    projects ||--o{ experiments : owns
    datasets ||--o{ test_cases : contains
    datasets ||--o{ evaluation_runs : supplies
    experiments ||--o{ evaluation_runs : identifies
    evaluation_runs ||--o{ evaluation_results : produces
    test_cases ||--o{ evaluation_results : receives
    projects ||--o| baselines : selects
    evaluation_runs ||--o| baselines : references
```

See [entity fields and transitions](reference/domain-model.md) and
[HTTP contracts](reference/api.md). The [architecture rationale](context/architecture.md)
covers dependency boundaries and future integration modes. [Technical debt](TECHNICAL_DEBT.md)
tracks where today's flow falls short of the intended evidence guarantees.
