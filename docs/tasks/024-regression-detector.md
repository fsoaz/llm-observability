# Task 024 — RegressionDetector

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 023

## Goal

Compare a candidate run against the project baseline and compute per-metric
deltas.

## Deliverables

- `RegressionDetector` service producing the structured delta format in
  [`../standards/conventions.md`](../standards/conventions.md#regression-delta-format)
  for every shared metric between baseline and candidate.
- `GET /evaluation-runs/{candidate_id}/compare/{baseline_id}`.
- Configurable `max_allowed_drop` per metric.
- Unit tests: no regression, borderline (exactly at threshold), and clear
  regression cases.

## Acceptance criteria

- The threshold boundary case (`delta == -max_allowed_drop`) is explicitly
  tested and its pass/fail behavior is a deliberate decision, not an
  accident of floating-point comparison.
