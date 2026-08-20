# Task 018 — Enterprise RAG regression dataset

> **Audience:** Implementers and AI agents only.

Status: done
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

## Implementation note

The v1 manifest contains all 14 genuine cases present in the upstream
Enterprise RAG repository on 2026-08-20. It deliberately uses the deliverable's
smaller-curated-set exception instead of padding the dataset to 100 cases with
synthetic filler. All six target categories are represented, and source IDs
and suites are retained in metadata for expansion into a future version.
