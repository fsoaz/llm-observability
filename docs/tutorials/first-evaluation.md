# First Evaluation

Run a full deterministic evaluation through the API: register a project,
import a dataset, create an experiment, and fetch results.

> **Configuration prerequisite:** Configure `ENTERPRISE_RAG_BASE_URL` and one
> supported Enterprise RAG credential, or construct the app with an
> `ApplicationRunner` and evaluator suite. Without a runner or evaluator suite,
> run creation returns `503` before writing data.

The default Compose service does not pass through the integration settings.
Review the [integration guide](../how-to/integrate-an-application.md) first.
A live consumer may call paid providers even with deterministic evaluators.

## What you will do

1. Create a project
2. Create a dataset and bulk-import test cases
3. Register an experiment
4. Trigger an evaluation run
5. Fetch per-case results

## Trigger the run

After creating the project, dataset cases, and experiment through their API
endpoints, submit their identifiers:

```bash
curl -sS -X POST http://localhost:8000/evaluation-runs \
  -H 'content-type: application/json' \
  -d '{
    "experiment_id": 1,
    "dataset_id": 1,
    "metadata": {"trigger": "tutorial"}
  }'
```

Execution is synchronous for the initial implementation. A successful response
is `201 Created` and normally has status `completed`; application failures are
reflected in its successful/failed case counts.

## Fetch status and results

```bash
curl -sS http://localhost:8000/evaluation-runs/1
curl -sS http://localhost:8000/evaluation-runs/1/results
curl -sS http://localhost:8000/evaluation-runs/1/summary
```

Results remain separate per test case and evaluator. Inspect `metric_name`,
`score`, `passed`, evaluator version, and details rather than treating the run as
one collapsed quality score.

Use the summary endpoint for run-level mean, median, percentile, and success-rate
statistics. Each response item represents exactly one metric name, so latency,
cost, retrieval, and validity scores remain independently explainable.

## Prerequisites

- Completed [`getting-started.md`](getting-started.md)
- API running locally (`podman compose up`)
- Milestone 2 evaluators implemented (Recall@K, MRR, NDCG, structured output,
  latency, cost)

## Related

- API reference: [`../reference/api.md`](../reference/api.md)
- Task spec: [`../tasks/015-full-evaluation-api.md`](../tasks/015-full-evaluation-api.md)
- Domain model: [`../reference/domain-model.md`](../reference/domain-model.md)
