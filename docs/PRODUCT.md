# AI evaluation and verification

Make AI application quality measurable, reproducible, verifiable and
enforceable throughout the software development lifecycle.

Engineering teams use the platform to compare applications on versioned
datasets and investigate regressions. Enterprise RAG is the first independent
consumer. The platform owns evaluation, evidence and policy assessment.
Consumers own inference, retrieval, agent orchestration and deployment.
General infrastructure monitoring and model training are outside scope.

## What engineers can do today

1. Register a project, create a named dataset version, add tagged cases and
   declare an experiment through the [API](reference/api.md).
2. Execute cases against a configured application. The default Enterprise RAG
   suite measures Recall@5, MRR, NDCG@5 and total integration latency.
   Explicit wiring can add structured output, cost, faithfulness and answer
   relevance. See the [evaluator contract](reference/evaluator-contract.md).
3. Inspect per-case results and summaries. Promote a completed run within its
   project, compare a completed candidate on the same dataset against the
   active baseline, and evaluate a policy through the API or [CLI](reference/cli.md).

The gate is advisory. A completed run can omit observations. The current
[gate](reference/policies.md) distinguishes detected evidence gaps from
measured violations. Clients can request the explicit outcome. Engineers retain release authority.

## Confirmed business rules for official evidence

These requirements extend what the current implementation guarantees.
The [integrity contract](context/evaluation-integrity.md) defines the details.

| Decision | Required basis |
|---|---|
| What was evaluated? | An immutable published dataset and suite, identified application configuration and explicit limits on what was verified. |
| Did every case count? | Account for every mandatory obligation. Preserve observed application failures as potential negative evidence and disclose missing measurements. |
| Is regression comparison justified? | Compare compatible populations and measurement definitions per metric. Use the correct direction, units and statistic. |
| What is the reference? | Scope automatic selection by project, immutable dataset version and suite identity. Establish a first baseline against absolute criteria and preserve promotion history. |
| Is the candidate technically eligible? | Confirmed mandatory violations take precedence. Otherwise insufficient evidence is inconclusive. Only PASS establishes eligibility. |

Independent security requirements can block approval. [Authorization](context/security.md#release-authority)
and exceptions leave the original assessment intact. See the
[engineering principles](context/product.md#engineering-principles),
[verified gaps](TECHNICAL_DEBT.md) and [planned work](ROADMAP.md).
