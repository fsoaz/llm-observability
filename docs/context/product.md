# Product

## What this is

A reusable, model-agnostic **LLM Evaluation Platform**: a shared service for
evaluating AI applications against versioned datasets, using pluggable
evaluators, tracked experiments, regression analysis, and release-quality
gates. The first real integration is an existing **Enterprise RAG**
application.

The platform is expected to evolve from an evaluation service into a
reusable **AI quality, verification, and governance layer** — see
[Long-term direction](#long-term-direction).

## Evaluation dimensions

The platform must be able to evaluate, across any registered AI application:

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

See [`architecture.md`](architecture.md) for how each dimension maps to
evaluator categories, and [`../reference/metrics.md`](../reference/metrics.md)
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
5. Make every evaluation reproducible.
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

```
LLM Evaluation Platform
        |
        v
AI Verification Platform
        |
        v
AI Release Governance
```

Every AI release should eventually carry: git commit, application version,
model, prompt version, dataset version, evaluator suite version, quality
results, security results, cost benchmark, latency benchmark, and human
approval — enough reproducible technical evidence to answer:

> **"Why was this AI version approved for production?"**

## Portfolio demonstration scenario

The README should eventually demonstrate a concrete research question and
its evidence-backed answer, e.g.:

> **Research question:** Does reranking improve Enterprise RAG enough to
> justify additional cost and latency?

```
Metric                  Baseline    Candidate    Change

Recall@5                84.0%       91.0%        +7.0%
MRR                     0.77        0.86         +0.09
NDCG@5                  0.81        0.89         +0.08
Faithfulness            91.0%       94.0%        +3.0%
Answer relevance        89.0%       92.0%        +3.0%
P95 latency             1.20s       1.60s        +33%
Cost/request             $0.008      $0.010       +25%
```

With an engineering conclusion such as:

> Candidate improves retrieval and answer quality materially, but increases
> latency and cost.
>
> **QUALITY GATE: PASS**
>
> Warning: P95 latency is approaching the configured 1.8s limit.

See [`roadmap.md`](roadmap.md) for the actual milestone plan that gets us
there, and [`../tasks/019-first-retrieval-experiment.md`](../tasks/019-first-retrieval-experiment.md)
for the specific experiment that produces this comparison.
