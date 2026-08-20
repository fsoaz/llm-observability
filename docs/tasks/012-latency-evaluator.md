# Task 012 — LatencyEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

Turn timing metadata supplied by the application into latency metrics.

## Deliverables

- `LatencyEvaluator` accepting `total_ms`, `retrieval_ms`, `reranking_ms`,
  `generation_ms`, `tool_ms`, `validation_ms`.
- Aggregation support: average, p50, p90, p95, p99 — average alone is never
  sufficient (Section 9.5).
- Unit tests for percentile calculation correctness against known
  distributions.

## Acceptance criteria

- Percentile aggregation is tested against a hand-computed distribution,
  not just "runs without error."
