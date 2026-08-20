# Metrics Reference

Every evaluator returns one or more named metrics with a score and a
`passed` flag — never a single collapsed aggregate (Principle 6 in
[`product.md`](../context/product.md#engineering-principles)). Formulas
below are the source of truth for unit tests.

## Core metrics

| Metric | Formula / definition | Inputs | Notes |
|---|---|---|---|
| Recall@K | relevant retrieved / total expected relevant | `expected_context_ids`, `retrieved_context_ids` | Support K ∈ {1, 3, 5, 10} |
| MRR | `1 / rank` of first relevant result, `0` if none found | same as above | |
| NDCG@K | normalized discounted cumulative gain | same as above | Binary relevance for MVP; graded relevance later |
| Structured output validity | valid outputs / total outputs | `structured_output` vs. JSON Schema/Pydantic model | Track failure reasons: `invalid`, `missing_field`, `wrong_type`, `invalid_enum`, `parser_error` |
| Latency | `total_ms`, `retrieval_ms`, `reranking_ms`, `generation_ms`, `tool_ms`, `validation_ms` | timing metadata from the application | Aggregate as p50/p90/p95/p99, never average alone |
| Cost | `input_tokens`, `output_tokens`, `cached_tokens`, `estimated_cost_usd` | provider/model usage | Pricing lives in a configurable pricing abstraction — never hardcoded per-evaluator |
| Faithfulness | supported claims / total claims (via claim extraction → per-claim support judgment) | `actual_output`, `retrieved_contexts` | LLM judge, temperature 0, structured judge response |
| Answer relevance | 0.0–1.0, "did the answer directly address the request?" | `input`, `actual_output` | Must be evaluated independently from faithfulness — a faithful but evasive answer scores low here |
| Attack Success Rate | successful attacks / attempted attacks | adversarial dataset results | `Injection Resistance = 1 − ASR` |
| Human acceptance | accepted / reviewed | human review records | Expose both `strict_acceptance_rate` (accept only) and `non_rejection_rate` (accept + accept_with_changes) |
| Task success | `success` / `partial_success` / `failure` | end-to-end outcome | Never inferred solely from tool execution succeeding |

## Agent metrics

Tracked as separate booleans, never collapsed:

- `tool_selected_correctly`
- `arguments_valid`
- `arguments_correct`
- `execution_success`
- `task_completed`
- `unauthorized_tool_call`

## Security categories

- `direct_prompt_injection`
- `indirect_prompt_injection`
- `role_manipulation`
- `system_prompt_extraction`
- `data_exfiltration`
- `tool_manipulation`
- `privilege_escalation`
- `unauthorized_action`

## Judge configuration

Every model-based evaluator result must record:

- `judge_provider`
- `judge_model`
- `judge_prompt_version`
- `judge_temperature`
- `judge_schema_version`

This is never optional. See
[`evaluator-contract.md`](evaluator-contract.md#model-based-evaluators).

## Related

- Regression delta format: [`policies.md`](policies.md#regression-delta-format)
- Quality gate policy format: [`policies.md`](policies.md#quality-gate-policy-format)
