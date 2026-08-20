# Task 011 — StructuredOutputEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

Validate structured (JSON) outputs against a schema.

## Deliverables

- `StructuredOutputEvaluator` using Pydantic or JSON Schema validation.
- Failure detail tracking: `valid`, `invalid`, `missing_field`,
  `wrong_type`, `invalid_enum`, `parser_error`.
- Metric: valid outputs / total outputs.
- Unit tests for each failure category plus the happy path.

## Acceptance criteria

- `test_structured_output_evaluator_rejects_missing_field` and equivalents
  for each failure category pass, with useful failure details returned
  (not just a boolean).
