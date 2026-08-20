# Task 025 — QualityGate

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 024

## Goal

Evaluate a run against a declarative quality policy and return a
release-grade PASS/FAIL decision with reasons.

## Deliverables

- `QualityGate` service reading the YAML/JSON policy format in
  [`../standards/conventions.md`](../standards/conventions.md#quality-gate-policy-format)
  (`required` minimums, `limits` maximums, `regression.max_metric_drop`).
- Returns `PASS`/`FAIL` plus a structured `violations` list — never a bare
  boolean (Section 19).
- Security metrics (Attack Success Rate) must be able to fail the gate
  independently of every other metric passing (Principle 15).
- Unit tests: `test_quality_gate_blocks_large_regression`, a required-metric
  violation, a limit violation, and a security-only failure with everything
  else passing.

## Acceptance criteria

- A candidate with an unacceptable regression is rejected automatically,
  with the specific violated metric(s) named in the response.
