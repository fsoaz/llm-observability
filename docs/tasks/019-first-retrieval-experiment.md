# Task 019 — Execute first retrieval experiment

> **Audience:** Implementers and AI agents only.

Status: externally pending — retrieval phase complete; live judge credentials absent
Depends on: Task 018; full completion also requires Tasks 020–022

## Goal

Answer the platform's first real research question: does reranking improve
retrieval and answer quality enough to justify its added latency and cost?

## Deliverables

- Baseline experiment: vector search, top_k=5, no reranker.
- Candidate experiment: vector search, top_k=20, reranker enabled,
  final_k=5.
- Both run against `enterprise-rag-regression-v1`, measuring Recall@5, MRR,
  NDCG@5, Faithfulness, Answer relevance, p50/p95 latency, average cost.
- All results persisted (this is the dry run for baseline promotion in
  Task 023).

## Acceptance criteria

- Produces a comparison table matching the shape in
  [`../context/product.md`](../context/product.md#portfolio-demonstration-scenario)
  — with real numbers, not placeholders.

## Execution status

The real retrieval comparison is recorded in
[`../execution/experiments/019-retrieval-phase.md`](../execution/experiments/019-retrieval-phase.md).
Recall@5, MRR and NDCG@5 were each 0.900 in both configurations across
10 positive cases out of 14. The harness compared `dense_only` with
`hybrid_rerank` (pool cap 50, at most three accessible chunks). This cannot
isolate reranking or demonstrate the specified 20-candidate comparison.

Before resuming, reconcile the harness with the approved design or obtain
owner approval for a revised comparison. Confirm effective configurations,
principals, authorized data transmission, judge credentials, pinned model,
budget and permission for paid calls. The full persisted live comparison
remains outstanding. Keep synthetic checks out of the results.
