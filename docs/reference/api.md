# API Reference

REST API surface for the MVP. All routes below are implemented (with Push
mode's `POST /evaluation-runs/{id}/cases` deferred past MVP). See
[`../tasks/015-full-evaluation-api.md`](../tasks/015-full-evaluation-api.md)
for the full evaluation flow.

> **Note:** When the API is running locally, FastAPI auto-generates interactive
> docs at `/docs` and the OpenAPI schema at `/openapi.json`. This file is the
> narrative reference; `/openapi.json` is the machine-readable source of truth.

## General conventions

- Runs link to datasets and experiments by ID. Retrieve those resources for
  version and declared configuration. Run metadata is optional and the API
  does not guarantee complete execution provenance.
- The service lacks built-in caller authentication and project permissions.
  Review [access requirements](../context/security.md#access-by-environment)
  before enabling remote access.
- Quality gate and comparison responses always return structured reasons,
  never a bare boolean — see [`policies.md`](policies.md).

## Health

```
GET /health
```

Added in Task 001 (bootstrap). Returns service status.

```json
{"status":"ok"}
```

## Projects

```text
POST /projects
GET  /projects
GET  /projects/{project_id}
```

Create a project:

```json
{
  "name": "Enterprise RAG",
  "slug": "enterprise-rag",
  "description": "Enterprise retrieval application"
}
```

`POST /projects` returns `201 Created`. All project endpoints return this
representation, with list returning an array ordered by `id`:

```json
{
  "id": 1,
  "name": "Enterprise RAG",
  "slug": "enterprise-rag",
  "description": "Enterprise retrieval application",
  "created_at": "2026-08-20T08:00:00+00:00",
  "updated_at": "2026-08-20T08:00:00+00:00"
}
```

The slug accepts lowercase letters and numbers separated by single hyphens.
Duplicate slugs return `409 Conflict`; missing project identifiers return
`404 Not Found`; invalid request fields return `422 Unprocessable Content`.

## Datasets

```text
POST /projects/{project_id}/datasets
GET  /projects/{project_id}/datasets
GET  /datasets/{dataset_id}
```

Create a dataset version:

```json
{
  "name": "Enterprise RAG Regression",
  "version": "v1",
  "description": "Initial regression dataset",
  "metadata": {
    "owner": "quality"
  }
}
```

`POST /projects/{project_id}/datasets` returns `201 Created`. Dataset detail
and list entries use this representation:

```json
{
  "id": 1,
  "project_id": 1,
  "name": "Enterprise RAG Regression",
  "version": "v1",
  "description": "Initial regression dataset",
  "created_at": "2026-08-20T08:00:00Z",
  "metadata": {
    "owner": "quality"
  }
}
```

Lists are ordered by `id`. Creating the same name/version twice in one project
returns `409 Conflict`. Missing projects or datasets return `404 Not Found`,
and invalid request fields return `422 Unprocessable Content`. Dataset versions
cannot be updated; create a new version instead.

## Test cases

```text
POST /datasets/{dataset_id}/cases
GET  /datasets/{dataset_id}/cases
POST /datasets/{dataset_id}/cases/bulk
```

Create one case:

```json
{
  "input": "What is the refund policy?",
  "expected_output": "Refunds are available within 30 days.",
  "expected_context_ids": ["refund-policy"],
  "tags": ["policy", "easy"],
  "metadata": {"locale": "en"}
}
```

Bulk-create 1–1000 cases in one transaction:

```json
{
  "cases": [
    {"input": "First question", "tags": ["easy"]},
    {"input": "Second question", "tags": ["security"]}
  ]
}
```

Both create routes return `201 Created`; bulk returns an array. Responses add
`id`, `dataset_id`, and `created_at`. Lists are ordered by `id`. Filter by tag:

```text
GET /datasets/{dataset_id}/cases?tag=security
```

Missing datasets return `404 Not Found`. Empty input, invalid list contents,
duplicate tags, and empty or oversized bulk requests return
`422 Unprocessable Content`.

The checked-in
[`enterprise-rag-regression-v1.json`](../../datasets/enterprise-rag-regression-v1.json)
manifest is compatible with the bulk route after selecting its `cases` field.
Its top-level `name`, `version`, and `source` fields describe the immutable
Dataset record and are not part of the bulk request body. See the
[`application integration guide`](../how-to/integrate-an-application.md#import-the-regression-dataset)
for a validated import command.

## Experiments

```text
POST /projects/{project_id}/experiments
GET  /projects/{project_id}/experiments
GET  /experiments/{experiment_id}
```

Create an experiment:

```json
{
  "name": "Reranker candidate",
  "configuration": {
    "retrieval": {"top_k": 20, "reranker": true},
    "generation": {"temperature": 0.2}
  },
  "git_commit": "abc123",
  "prompt_version": "prompt-v2",
  "model": "gpt-5"
}
```

Create returns `201 Created`; list/detail responses add `id`, `project_id`,
and `created_at`. Lists are ordered by `id`. Missing projects or experiments
return `404 Not Found`; invalid fields return `422 Unprocessable Content`.

## Evaluation runs

```text
POST /evaluation-runs
GET  /evaluation-runs/{run_id}
GET  /evaluation-runs/{run_id}/results
GET  /evaluation-runs/{run_id}/summary
```

Task 015 implements synchronous Pull-mode execution. Task 017 supplies the first
real adapter: when `ENTERPRISE_RAG_BASE_URL` and exactly one authentication mode
are configured, the API lazily installs Enterprise RAG plus a default retrieval
suite (Recall@5, MRR, NDCG@5, total latency). Explicit app-level runner/evaluator
configuration still takes precedence. Without either configuration path,
`POST /evaluation-runs` returns `503 Service Unavailable` without creating a run.

Create and execute a run:

```json
{
  "experiment_id": 1,
  "dataset_id": 1,
  "metadata": {"trigger": "manual"}
}
```

The selected experiment and dataset must exist and belong to the same project.
The endpoint creates a pending run, executes every dataset case immediately,
and returns `201 Created` with the terminal run:

```json
{
  "id": 1,
  "experiment_id": 1,
  "dataset_id": 1,
  "status": "completed",
  "started_at": "2026-08-20T12:00:00Z",
  "completed_at": "2026-08-20T12:00:01Z",
  "total_cases": 1,
  "successful_cases": 1,
  "failed_cases": 0,
  "metadata": {"trigger": "manual"}
}
```

`GET /evaluation-runs/{run_id}` returns the same representation. Results are
ordered by persistence ID and retain individual metric outcomes—even a failed
metric does not imply that application execution failed:

```json
[
  {
    "id": 1,
    "evaluation_run_id": 1,
    "test_case_id": 1,
    "evaluator_name": "mrr",
    "evaluator_version": "1.0.0",
    "metric_name": "mrr",
    "score": 0.5,
    "passed": true,
    "details": {"first_relevant_rank": 2},
    "created_at": "2026-08-20T12:00:00Z"
  }
]
```

Missing targets or run IDs return `404`; cross-project dataset/experiment pairs
return `422`; non-positive request IDs fail request validation with `422`.

The summary endpoint groups results strictly by `metric_name` and preserves the
first-seen metric order. It never blends unrelated dimensions:

```json
[
  {
    "metric_name": "mrr",
    "count": 100,
    "mean": 0.77,
    "median": 0.8,
    "p50": 0.8,
    "p90": 1.0,
    "p95": 1.0,
    "p99": 1.0,
    "success_rate": 0.92
  }
]
```

Mean and percentiles operate on scores; success rate is passed results divided
by result count. Percentiles use linear interpolation at `(n - 1) × p`.
Completed runs with no results return `[]`.

Evaluate a persisted candidate against its active baseline and a strict policy:

```text
POST /evaluation-runs/{run_id}/gate
```

The JSON request uses the policy format in
[`policies.md`](policies.md#quality-gate-policy-format). On success the response is
a structured advisory decision such as `{"passed": true, "violations": []}` or a
non-passing decision with named violations. Add `?include_outcome=true` to
receive `outcome` (`PASS`, `FAIL` or `INCONCLUSIVE`). Only `PASS` sets `passed`
to true. All three return `200 OK`. Missing
targets return `404`, non-completed runs return `409`, and missing/incomparable
baselines return `422`.

## Comparisons

```text
GET /evaluation-runs/{candidate_id}/compare/{baseline_id}
```

The supplied baseline must be the candidate project's active baseline. Both
runs must be completed, belong to the same project, and use the same dataset.
Configure per-metric degradation tolerances with repeated query entries:

```text
GET /evaluation-runs/52/compare/42?threshold=faithfulness=0.02&threshold=mrr=0.01
```

The response contains one item for every shared metric, preserving baseline
metric order:

```json
[
  {
    "metric": "faithfulness",
    "baseline": 0.94,
    "candidate": 0.91,
    "delta": -0.03,
    "max_allowed_drop": 0.02,
    "regression": true
  }
]
```

Omitted metric thresholds default to `0`. A change at the tolerance is not a
regression. Missing runs return `404`; non-completed runs return `409`; invalid
thresholds, inactive baselines, or incomparable project/dataset targets return
`422`. See [`policies.md`](policies.md#regression-delta-format).

## Baselines

```text
POST /projects/{project_id}/baseline
GET  /projects/{project_id}/baseline
```

A baseline is a completed `EvaluationRun` designated as a project's approved
reference. Promote or replace it with:

```json
{
  "evaluation_run_id": 42,
  "created_by": "quality-owner@example.com"
}
```

Both routes return the active baseline with `id`, `project_id`,
`evaluation_run_id`, `created_at`, and `created_by`. Promotion returns `200 OK`;
promoting a second completed run atomically replaces the same project's active
baseline. A pending, running, failed, or cancelled run returns `409 Conflict`.
Missing projects/runs/baselines return `404`; a run owned by another project
returns `422`. The API does not promote Task 019's credential-deferred real run
automatically.

## Integration modes

- **Pull mode** — the platform invokes an `ApplicationRunner` adapter to
  execute test cases against the target application. Implemented first, for
  Enterprise RAG.
- **Push mode** — an external application submits execution traces via
  `POST /evaluation-runs/{id}/cases`. Not built in MVP; the API must not
  preclude it.

See [`../context/architecture.md`](../context/architecture.md#application-integration-modes)
for underlying contracts.

## Related

- Domain entities: [`domain-model.md`](domain-model.md)
- Legacy pointer: [`../standards/api_rules.md`](../standards/api_rules.md)
  (redirects here)
