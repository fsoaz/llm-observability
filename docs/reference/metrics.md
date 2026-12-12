# Metrics Reference

Every evaluator returns one named metric per invocation with a score and a
`passed` flag — never a single collapsed aggregate (Principle 6 in
[`product.md`](../context/product.md#engineering-principles)). Formulas
below are the source of truth for unit tests.

## Core metrics

| Metric | Formula / definition | Inputs | Notes |
|---|---|---|---|
| Recall@K | unique expected IDs present in top K / total unique expected IDs | `expected_context_ids`, `retrieved_context_ids` | K ∈ {1, 3, 5, 10}; empty expected set scores 1.0 |
| MRR | `1 / rank` of first relevant result, `0` if none found | same as above | Empty expected/retrieved sets score 0.0; passes when score > 0 |
| NDCG@K | `DCG@K / ideal_DCG@K`, with binary gain discounted by `log2(rank + 1)` | same as above | K ∈ {1, 3, 5, 10}; empty relevance/ranking scores 0.0; graded relevance later |
| Structured output validity | mean of per-case binary validity scores = valid outputs / total outputs | `structured_output`, falling back to raw `actual_output`, vs. a Pydantic model | Strict validation; track `invalid`, `missing_field`, `wrong_type`, `invalid_enum`, `parser_error` |
| Latency | natural-unit milliseconds for `total_ms`, `retrieval_ms`, `reranking_ms`, `generation_ms`, `tool_ms`, or `validation_ms` | numeric, finite, non-negative timing metadata from the application | Aggregate each dimension independently as average and p50/p90/p95/p99; percentiles use linear interpolation at position `(n - 1) × p` |
| Cost | `((input_tokens − cached_tokens) × input_rate + cached_tokens × cached_rate + output_tokens × output_rate) / 1,000,000`, with per-million-token USD rates | provider, model, non-negative integer usage, optional application-reported estimate | `cached_tokens ≤ input_tokens`; rates come from an injected pricing table; a separate helper computes total, per-request and per-success costs |
| Faithfulness | supported claims / total claims (via claim extraction → per-claim support judgment) | `actual_output`, `retrieved_contexts` | LLM judge, temperature 0, strict claim/evidence response; zero claims score 1.0; default pass threshold 1.0 |
| Answer relevance | strict judge score from 0.0–1.0, "did the answer directly address the request?" | `input`, `actual_output` | Temperature 0; contexts excluded; default pass threshold 0.8; reason is `direct`, `partial`, `evasive`, `off_topic`, or `no_answer` |

## Planned metrics

These definitions have no built-in evaluator yet.

| Metric | Formula / definition | Inputs | Notes |
|---|---|---|---|
| Attack Success Rate | successful attacks / attempted attacks | adversarial dataset results | `Injection Resistance = 1 − ASR` |
| Human acceptance | accepted / reviewed | human review records | Expose both `strict_acceptance_rate` (accept only) and `non_rejection_rate` (accept + accept_with_changes) |
| Task success | `success` / `partial_success` / `failure` | end-to-end outcome | Never inferred solely from tool execution succeeding |

## Run-level aggregation

Task 016 groups persisted results by exact `metric_name`; unrelated metrics are
never blended. Each group exposes count, mean, median, p50, p90, p95, p99, and
success rate (`passed count / result count`). Percentiles use the same linear
interpolation as latency: sorted position `(n - 1) × p`, interpolating between
surrounding samples. A singleton returns its score for every distribution
statistic, an empty run returns no groups, and non-finite scores are rejected.

Counts reflect persisted observations. The summary does not establish coverage
or check evaluator versions. The Enterprise RAG adapter's `total_ms` spans the
chat request and query lookup. The default suite omits cost and judge evaluators.
See [gate limitations](policies.md#current-limitations).

## Agent metrics

Planned as separate booleans.

- `tool_selected_correctly`
- `arguments_valid`
- `arguments_correct`
- `execution_success`
- `task_completed`
- `unauthorized_tool_call`

## Security categories

Proposed categories for future security evaluation.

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
[`evaluator-contract.md`](evaluator-contract.md#model-based).

## Related

- Regression delta format: [`policies.md`](policies.md#regression-delta-format)
- Quality gate policy format: [`policies.md`](policies.md#quality-gate-policy-format)
