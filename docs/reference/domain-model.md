# Domain Model Reference

Core entities and the evaluation case object evaluators operate on. For
architectural rationale, see
[`../context/architecture.md`](../context/architecture.md).

## Entities

| Entity | Purpose | Key fields |
|---|---|---|
| **Project** | An AI application registered in the platform (e.g. `enterprise-rag`) | id, name, slug, description |
| **Dataset** | A versioned collection of evaluation cases | id, project_id, name, version, metadata |
| **TestCase** | One evaluation scenario | see `EvaluationCase` below; persists `tags` (e.g. `["retrieval", "refund-policy", "easy"]`) |
| **Experiment** | A declared configuration | id, project_id, name, configuration (json), git_commit, prompt_version, model |
| **EvaluationRun** | One execution of a dataset against an experiment | id, experiment_id, dataset_id, status, started_at, completed_at, total/successful/failed_cases |
| **EvaluationResult** | One evaluator result for one test case | id, evaluation_run_id, test_case_id, evaluator_name, evaluator_version, metric_name, score, passed, details |
| **Baseline** | The selected reference evaluation run for a project | id, project_id, evaluation_run_id, created_at, created_by — one active baseline per project initially |

## Project

Implemented in Task 002. A project has the following fields:

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Database-generated identity primary key |
| `name` | string | Required, 1–255 characters |
| `slug` | string | Required, unique, 1–255 lowercase letters, numbers, and single hyphens |
| `description` | string or null | Optional |
| `created_at` | date-time | Database-generated, timezone-aware |
| `updated_at` | date-time | Database-generated, timezone-aware |

## Dataset

Implemented in Task 003. A dataset has the following fields:

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Database-generated identity primary key |
| `project_id` | integer | Required reference to an existing project |
| `name` | string | Required, 1–255 characters |
| `version` | string | Required, 1–64 characters |
| `description` | string or null | Optional |
| `created_at` | date-time | Database-generated, timezone-aware |
| `metadata` | JSON object | Optional; defaults to `{}` |

`(project_id, name, version)` is unique. The API has no dataset update
operation, but callers can still append cases to an existing version after a
run or promotion. Dataset identity alone cannot prove identical case membership.
See the [publication requirements](../context/evaluation-integrity.md#define-the-experiment-before-execution).

## TestCase

Implemented in Task 004. A test case has the following fields:

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Database-generated identity primary key |
| `dataset_id` | integer | Required reference to an existing dataset |
| `input` | string | Required and non-empty |
| `expected_output` | string or null | Optional expected answer |
| `expected_context_ids` | array of strings | No empty values; defaults to `[]` |
| `tags` | array of strings | No empty or duplicate values; defaults to `[]` |
| `metadata` | JSON object | Optional; defaults to `{}` |
| `created_at` | date-time | Database-generated, timezone-aware |

Tags are stored as JSONB and indexed with GIN for containment filtering.

## Experiment

Implemented in Task 005. An experiment has the following fields:

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Database-generated identity primary key |
| `project_id` | integer | Required reference to an existing project |
| `name` | string | Required, 1–255 characters |
| `configuration` | JSON object | Arbitrary nested JSON; defaults to `{}` |
| `git_commit` | string | Required, 1–255 characters |
| `prompt_version` | string | Required, 1–255 characters |
| `model` | string | Required, 1–255 characters |
| `created_at` | date-time | Database-generated, timezone-aware |

The API stores the declared configuration as JSON. It does not apply the
configuration to the runner or verify the effective runtime identity.

## EvaluationRun status

```text
pending → running → completed | failed | cancelled
```

Implemented in Task 006. EvaluationRun fields are:

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Database-generated identity primary key |
| `experiment_id` | integer | Required, indexed experiment reference |
| `dataset_id` | integer | Required, indexed dataset reference |
| `status` | string | `pending`, `running`, `completed`, `failed`, or `cancelled` |
| `started_at` | date-time or null | Set when entering `running` |
| `completed_at` | date-time or null | Set when entering a terminal state |
| `total_cases` | integer | Non-negative |
| `successful_cases` | integer | Non-negative and within total |
| `failed_cases` | integer | Non-negative and within total |
| `metadata` | JSON object | Defaults to `{}` |

Only `pending → running` and `running → completed | failed | cancelled` are
valid. Domain transition methods return a new immutable value and reject every
other transition. A completed run derives total cases from successful plus
failed cases. Evaluator failures do not change these execution counts.
A completed run can have zero successful cases. Dataset and experiment must belong to the same project.

## Baseline

Implemented in Task 023. A baseline contains:

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Database-generated identity primary key |
| `project_id` | integer | Unique active project reference |
| `evaluation_run_id` | integer | Unique completed run reference |
| `created_at` | date-time | Database-generated; refreshed on replacement |
| `created_by` | string | Required promotion actor, 1–255 characters |

Each project has at most one active baseline. Promoting another completed run
updates that row atomically. The use case validates run status and follows the
run's experiment back to its owning project before persistence. Non-completed
or cross-project runs cannot be promoted. The use case does not check evidence
coverage or policy acceptance. Replacement overwrites the promotion fields.
`created_by` is a caller-supplied label.

## EvaluationCase

The object evaluators actually operate on (built from persisted test cases
plus application execution output):

```python
class EvaluationCase(BaseModel):
    input: str
    expected_output: str | None = None
    actual_output: str | None = None
    expected_context_ids: list[str] = Field(default_factory=list)
    retrieved_context_ids: list[str] = Field(default_factory=list)
    retrieved_contexts: list[str] = Field(default_factory=list)
    expected_tool_calls: list[dict] = Field(default_factory=list)
    actual_tool_calls: list[dict] = Field(default_factory=list)
    structured_output: dict | None = None
    expected_metadata: dict = Field(default_factory=dict)
    metadata: dict = Field(default_factory=dict)
```

The value is frozen and rejects empty `input`. Each collection uses an isolated
default factory, so cases never share mutable defaults.

## EvaluationResult

Implemented in Task 007. Each result stores one named metric with evaluator
name/version, numeric score, passed flag, JSON details, and creation time.
Persisted results reference both an evaluation run and test case through
indexed foreign keys.

## ApplicationExecution

Implemented in Task 014 as the Pull-mode boundary between an application
adapter and the evaluation engine. It carries optional `actual_output`,
retrieved context IDs and content, actual tool calls, optional parsed structured
output, and runtime metadata such as latency and token usage. The engine combines
it with a persisted `TestCase` to build `EvaluationCase`; no application identity
is exposed to evaluators.

The Enterprise RAG adapter populates `actual_output`, all retrieved chunk IDs,
available citation text, and runtime metadata: `total_ms`, provider/model,
input/output/cached tokens, reported cost, upstream query ID, retrieval strategy,
groundedness verdict, and citation coverage. The upstream query record is the
authoritative answer/retrieval source rather than reconstructed token events.

## Related

- Evaluator contract: [`evaluator-contract.md`](evaluator-contract.md)
- Glossary: [`glossary.md`](glossary.md)
