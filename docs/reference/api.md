# API Reference

REST API surface for the MVP. All routes are implementation targets — nothing
here is built until the corresponding tasks land. See
[`../tasks/015-full-evaluation-api.md`](../tasks/015-full-evaluation-api.md)
for the full evaluation flow.

> **Note:** When the API is running locally, FastAPI auto-generates interactive
> docs at `/docs` and the OpenAPI schema at `/openapi.json`. This file is the
> narrative reference; `/openapi.json` is the machine-readable source of truth
> once implemented.

## General conventions

- Every list/detail response carries enough metadata to explain how a result
  was produced (dataset version, git commit, model, evaluator versions) —
  Principle 12 in [`product.md`](../context/product.md#engineering-principles).
- Quality gate and comparison responses always return structured reasons,
  never a bare boolean — see [`policies.md`](policies.md).

## Health

```
GET /health
```

Added in Task 001 (bootstrap). Returns service status.

## Projects

```
POST /projects
GET  /projects
GET  /projects/{project_id}
```

## Datasets

```
POST /projects/{project_id}/datasets
GET  /projects/{project_id}/datasets
GET  /datasets/{dataset_id}
```

## Test cases

```
POST /datasets/{dataset_id}/cases
GET  /datasets/{dataset_id}/cases
POST /datasets/{dataset_id}/cases/bulk
```

## Experiments

```
POST /projects/{project_id}/experiments
GET  /projects/{project_id}/experiments
GET  /experiments/{experiment_id}
```

## Evaluation runs

```
POST /evaluation-runs
GET  /evaluation-runs/{run_id}
GET  /evaluation-runs/{run_id}/results
```

## Comparisons

```
GET /evaluation-runs/{candidate_id}/compare/{baseline_id}
```

Returns a structured per-metric delta. See
[`policies.md`](policies.md#regression-delta-format).

## Baselines

```
POST /projects/{project_id}/baseline
GET  /projects/{project_id}/baseline
```

A baseline is an `EvaluationRun` designated as a project's approved
reference (one active baseline per project initially).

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
