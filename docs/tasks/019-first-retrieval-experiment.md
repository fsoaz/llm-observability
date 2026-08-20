# Task 019 — Execute first retrieval experiment

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 018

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
