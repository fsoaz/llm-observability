# First Evaluation

Run a full deterministic evaluation through the API: register a project,
import a dataset, create an experiment, and fetch results.

> **Note:** This tutorial is planned for **Milestone 3** (Task 015 — Full
> evaluation API). It is not available until the evaluation engine and API
> endpoints are implemented.

## What you will do

1. Create a project
2. Create a dataset and bulk-import test cases
3. Register an experiment
4. Trigger an evaluation run
5. Fetch per-case results

## Prerequisites

- Completed [`getting-started.md`](getting-started.md)
- API running locally (`docker compose up`)
- Milestone 2 evaluators implemented (Recall@K, MRR, NDCG, structured output,
  latency, cost)

## Related

- API reference: [`../reference/api.md`](../reference/api.md)
- Task spec: [`../tasks/015-full-evaluation-api.md`](../tasks/015-full-evaluation-api.md)
- Domain model: [`../reference/domain-model.md`](../reference/domain-model.md)
