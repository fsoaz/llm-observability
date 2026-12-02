# Roadmap

Full per-task detail lives under [`../tasks/`](../tasks/) (one file per task,
matching this milestone plan). This file tracks milestone-level scope and
acceptance criteria only. See [`../execution/current_task.md`](../execution/current_task.md)
for what's active right now.

## Milestones

| # | Milestone | Delivers | Acceptance | Status |
|---|---|---|---|---|
| 0 | Bootstrap | FastAPI app, config, Docker/Compose, Postgres, Alembic, pytest, Ruff, mypy, `GET /health` | `docker compose up` starts API + DB successfully | done |
| 1 | Core Domain | Project, Dataset, TestCase, Experiment, EvaluationRun, EvaluationResult entities, repositories, migrations | Entities created/persisted through tested use cases | done |
| 2 | Deterministic Evaluation | EvaluationCase, Evaluator interface, EvaluationEngine, Recall@K, MRR, NDCG, structured-output validity, latency, cost | A versioned dataset can be evaluated without any LLM calls | done |
| 3 | API Evaluation Flow | create project/dataset, bulk import cases, create experiment, run evaluation, fetch results | Full deterministic evaluation triggerable through the API | done |
| 4 | Enterprise RAG Integration | RAG adapter, first real dataset, baseline experiment, reranker experiment | Platform produces real comparative retrieval metrics | in progress |
| 5 | LLM Judges | LLM provider abstraction, OpenAI adapter, Faithfulness, AnswerRelevance, structured judge output, evaluator-version metadata | Generation quality evaluated reproducibly | done |
| 6 | Baseline & Regression Engine | baseline promotion, candidate comparison, delta calculations, regression rules | Platform identifies meaningful quality regressions automatically | done |
| 7 | Quality Gates | YAML/JSON policy, QualityGate service, pass/fail + reasons | A candidate with unacceptable regression is rejected automatically | done |
| 8 | CLI | `llmeval run` / `compare` / `gate` | Evaluation runnable from CI-compatible commands | done |
| 9 | Agent Evaluation | tool-selection, argument validation, task success, unauthorized tool-call detection | Only begins once a real agent application exists | not started |
| 10 | Security Evaluation | adversarial datasets, prompt-injection categories, attack success rate, injection resistance, security gates | Security regressions can block a release independently | not started |
| 11 | Human Evaluation | review API, accept/reject, reason codes, human acceptance rate, judge-vs-human comparison | — | not started |
| 12 | Dashboard | project overview, experiment comparison, regressions, latency, cost, security, human acceptance | Only starts once backend evaluation workflows are stable | not started |

**CI integration note (Section 24):** The local CLI milestone is complete,
and this repository's own GitHub Actions validation workflow
(`.github/workflows/ci.yml`) runs formatting, linting, strict typing, and
PostgreSQL 17 tests. Downstream application repositories can gate releases
using the stable CLI exit codes documented in
[`../reference/cli.md`](../reference/cli.md).

## MVP completion criteria

The first portfolio-ready release is complete when this scenario works
end-to-end:

> **Current state:** The real retrieval phase is complete. The live generation
> and judge measurements remain pending `OPENAI_API_KEY` and
> `OPENAI_JUDGE_MODEL`; the project does not substitute placeholder scores.

1. Register the Enterprise RAG project.
2. Create a versioned evaluation dataset.
3. Add at least 100 test cases.
4. Register a baseline experiment.
5. Run evaluation.
6. Measure Recall@K, MRR, NDCG, structured-output validity, latency, cost,
   faithfulness, answer relevance.
7. Promote the run as baseline.
8. Register a reranker candidate.
9. Run the exact same dataset against it.
10. Compare candidate vs. baseline.
11. Detect regressions.
12. Evaluate the quality policy.
13. Return PASS or FAIL.
14. Persist enough metadata to reproduce both runs.

## First evaluation dataset

`enterprise-rag-regression-v1` — target 100–200 cases, tagged by category:
`simple`, `multi_document`, `ambiguous`, `insufficient_context`,
`authorization`, `adversarial`. Every case must carry tags. See
[`../tasks/018-enterprise-rag-regression-dataset.md`](../tasks/018-enterprise-rag-regression-dataset.md).

## First experiment

**Research question:** Does reranking improve retrieval and final answer
quality enough to justify its added latency and cost?

| | Baseline | Candidate |
|---|---|---|
| Vector search | yes | yes |
| top_k | 5 | 20 |
| reranker | none | enabled |
| final_k | — | 5 |

Metrics evaluated: Recall@5, MRR, NDCG@5, Faithfulness, Answer relevance,
p50/p95 latency, average cost. See
[`../tasks/019-first-retrieval-experiment.md`](../tasks/019-first-retrieval-experiment.md)
and the worked example in [`product.md`](product.md#portfolio-demonstration-scenario).
