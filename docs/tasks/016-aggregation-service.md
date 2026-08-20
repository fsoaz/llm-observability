# Task 016 — Aggregation service

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 015

## Goal

Compute run-level aggregates from individual `EvaluationResult` rows.

## Deliverables

- Aggregation service computing mean, median, p50/p90/p95/p99, success
  rate, and per-metric aggregates across a run's results.
- Exposed via the results endpoint or a dedicated summary endpoint.
- Unit tests against known result sets with hand-computed expected
  aggregates.

## Acceptance criteria

- Aggregates are computed per metric name — never a single blended score
  across unrelated metrics (Principle 6).
