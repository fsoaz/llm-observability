# Task 018 — Enterprise RAG regression dataset

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 004, Task 017

## Goal

Create the platform's first real, useful evaluation dataset:
`enterprise-rag-regression-v1`.

## Deliverables

- Minimum 100 test cases (target 100–200), each tagged by category:
  `simple`, `multi_document`, `ambiguous`, `insufficient_context`,
  `authorization`, `adversarial`.
- Every case includes `input`, `expected_output` (where applicable),
  `expected_context_ids`, and `tags` — see the worked example in
  [`../context/roadmap.md`](../context/roadmap.md#first-evaluation-dataset).
- If fewer real cases currently exist, start with a smaller curated set but
  keep the schema ready for expansion — do not pad with synthetic filler to
  hit the count.

## Acceptance criteria

- Dataset is versioned (`v1`) and immutable once it's used in a baseline
  run (Task 003's immutability rule applies).
