# Product principles and evaluation objectives

## What this is

See [product scope, features and business rules](../PRODUCT.md).

Prioritize correctness and reliability, then reproducibility and traceability,
regression detection, release evidence, governance, interoperability, usability
and finally scaling with adoption. [Security and confidentiality](security.md)
apply at every stage.

## Evaluation dimensions

These product objectives include future capabilities. Select dimensions relevant
to each application.

| Dimension | What it answers |
|---|---|
| Retrieval recall | Did we retrieve the documents we needed? |
| Ranking quality | Were the right documents ranked highly? |
| Faithfulness | Are the answer's claims supported by retrieved context? |
| Answer relevance | Did the answer address what the user actually asked? |
| Tool-call success | Did the agent select and execute tools correctly? |
| Structured output validity | Did the output conform to its schema? |
| Prompt-injection resistance | Does the system resist adversarial inputs? |
| Latency | How fast is the system, across the distribution (not just average)? |
| Cost | What does a request/task actually cost? |
| Human acceptance rate | Would a human reviewer accept this output? |
| Task success | Did the system accomplish the user's actual intent? |

See the [evaluator contract](../reference/evaluator-contract.md) for available
evaluators, and [`../reference/metrics.md`](../reference/metrics.md)
for exact metric formulas.

## Engineering principles

These govern every implementation decision on this project (see
[`standards/ai_agent_rules.md`](../standards/ai_agent_rules.md) for the
working-process rules that enforce them):

1. Prefer explicit, testable abstractions over framework-heavy design.
2. Keep the platform model-provider agnostic.
3. Separate deterministic, LLM-based, and human evaluations — never blend them.
4. Treat datasets, prompts, evaluators, configurations, and baselines as
   versioned artifacts.
5. State which [reproducibility guarantees](evaluation-integrity.md#preserve-what-supports-the-conclusion) the evidence supports.
6. Never collapse results into a single aggregate score when individual
   dimensions matter — always expose per-metric detail.
7. Prefer deterministic evaluation whenever possible; reach for an LLM judge
   only when a metric genuinely requires semantic judgment.
8. Keep evaluator implementations pluggable.
9. Do not over-engineer Clean Architecture boundaries around evaluation logic
   that changes quickly.
10. All core domain logic must be testable without external APIs.
11. External provider calls must be abstracted behind interfaces/adapters.
12. Evaluation runs must retain enough metadata to explain how a result was
    produced.
13. Regressions must be detectable automatically.
14. Production releases should eventually be backed by evaluation evidence.
15. Security regressions must be able to block releases independently of
    aggregate quality — a quality improvement never masks a security
    regression.

## Long-term direction

```text
LLM Evaluation Platform
        |
        v
AI Verification Platform
        |
        v
AI Release Governance
```

Today engineers interpret advisory gate results. Future verification can
enforce team-defined requirements in CI. Delegated governance should support
auditable decisions and authorized exceptions while people retain accountability.

> Why was this version of an AI application considered acceptable for production?

## Portfolio demonstration scenario

The [recorded retrieval comparison](../execution/experiments/019-retrieval-phase.md)
found no improvement on ten positive-context cases among 14 curated cases.
Generation quality, latency and cost remain pending. The dense and hybrid
strategies differ in multiple ways, so the comparison cannot isolate reranking.

The agreed research direction is to compare complete operational configurations
first, then isolate reranking with controlled retrieval inputs and a sufficiently
large candidate pool. Report baseline, candidate and delta for Recall@5, MRR,
NDCG@5, faithfulness, answer relevance, p50/p95 latency and average application
cost. Include coverage, experimental controls, uncertainty and the reasons
behind the assessment. Preserve a sanitized evidence package that supports
the conclusions, even if no improvement is observed.

Use this report structure for each measurement. Populate it only with
supported observations and identify missing evidence explicitly.

| Metric and statistic | Population and coverage | Baseline | Candidate | Delta | Policy criterion | Assessment and limitations |
|---|---|---|---|---|---|---|
| Recall@5 | 10 positive cases | 0.900 | 0.900 | 0.000 | No recorded gate | Retrieval only, no observed gain |

See the [roadmap](../ROADMAP.md) for how this relates to the recorded
[Task 019 specification](../tasks/019-first-retrieval-experiment.md).
