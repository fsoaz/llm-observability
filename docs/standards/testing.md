# Testing Standards

Every implementation task must include tests — see the
[Definition of Done](ai_agent_rules.md#definition-of-done).

## Unit tests

Cover: metric formulas, evaluator behavior, value objects, quality-gate
rules, regression detection, cost calculations. These must run without any
external API or database.

Representative examples (naming pattern to follow):
```
test_recall_returns_one_when_all_relevant_docs_found
test_recall_returns_zero_when_none_found
test_mrr_uses_first_relevant_rank
test_structured_output_evaluator_rejects_missing_field
test_quality_gate_blocks_large_regression
```

## Integration tests

Cover: PostgreSQL repositories, API endpoints, evaluation-run persistence,
baseline promotion, candidate comparison. Use a disposable test database —
never point integration tests at a shared/dev database.

## LLM judge tests

Mock provider responses for standard unit tests — real provider calls must
never be required for normal CI. Optional live tests may be marked
`@pytest.mark.live` and excluded from the default run.

## Non-functional requirements

**Reproducibility** — every run records: `dataset_version`, `git_commit`,
`model`, `model_parameters`, `prompt_version`, `evaluator_versions`,
`judge_configuration`, `timestamp`.

**Idempotency** — avoid duplicate official runs from repeated requests;
support idempotency keys where appropriate.

**Observability** — every evaluation run emits structured logs including
`run_id`, `project_id`, `dataset_id`, `experiment_id`, `test_case_id`,
`evaluator`, `duration_ms`, `status`.

**Security** — never persist API keys; use environment variables or a
secret-manager-compatible settings source. Sanitize logs to reduce
accidental prompt or credential leakage.
