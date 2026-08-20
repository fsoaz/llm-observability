# Task 008 — RetrievalRecallEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

First concrete deterministic evaluator: Recall@K.

## Deliverables

- `RetrievalRecallEvaluator` supporting Recall@1, @3, @5, @10.
- Formula: relevant retrieved documents / total expected relevant
  documents. Inputs: `expected_context_ids`, `retrieved_context_ids`.
  Output: `{"metric": "recall_at_5", "score": 0.8}`.
- Full unit test coverage per K value, including edge cases (empty
  expected set, empty retrieved set, all/none relevant).

## Acceptance criteria

- `test_recall_returns_one_when_all_relevant_docs_found`,
  `test_recall_returns_zero_when_none_found`, and equivalent cases for each
  supported K all pass. See
  [`../standards/conventions.md`](../standards/conventions.md#metric-reference)
  for the formula reference.
