# Task 010 — NDCGEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

Normalized Discounted Cumulative Gain evaluator.

## Deliverables

- `NDCGEvaluator` with binary relevance for the MVP (graded relevance is a
  documented future extension, not built now).
- Docstring/comment explaining the mathematical behavior (DCG, ideal DCG,
  normalization) since NDCG is the least self-explanatory metric here.
- Unit tests covering perfect ranking, worst-case ranking, and partial
  relevance.

## Acceptance criteria

- Output matches hand-computed NDCG@K values for at least 2–3 worked test
  vectors, not just implementation-derived expectations.
