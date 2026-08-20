# Task 009 — MRREvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

Mean Reciprocal Rank evaluator.

## Deliverables

- `MRREvaluator`: `1 / rank` of the first relevant retrieved document; `0`
  if no relevant document was retrieved.
- Unit tests: first-position relevant, mid-list relevant, no relevant
  result, empty retrieved list.

## Acceptance criteria

- `test_mrr_uses_first_relevant_rank` and the no-match-returns-zero case
  both pass.
