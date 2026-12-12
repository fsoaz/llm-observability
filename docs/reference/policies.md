# Policies Reference

Formats for regression comparison and quality gate evaluation.

## Regression delta format

Comparison responses return a structured per-metric delta — never just a
pass/fail boolean.

```json
{
  "metric": "faithfulness",
  "baseline": 0.94,
  "candidate": 0.91,
  "delta": -0.03,
  "max_allowed_drop": 0.02,
  "regression": true
}
```

The comparison endpoint uses means for shared metric names. Delta is always
candidate minus baseline. The legacy field `max_allowed_drop` is an absolute
degradation tolerance in the metric's own units. Equality is allowed.

Increases are worse for `total_ms`, `retrieval_ms`, `reranking_ms`,
`generation_ms`, `tool_ms`, `validation_ms`, `p95_latency_ms`,
`estimated_cost_usd`, `average_cost_usd` and `attack_success_rate`. For all
other names decreases are worse. Review [direction](../../src/application/regression_detector.py)
before adding metrics. The comparison endpoint is exploratory and does not
perform the gate's coverage checks.

## Quality gate policy format

```yaml
statistics:
  total_ms: p95
required:
  recall_at_5: { min: 0.90 }
limits:
  total_ms: { max: 1800 }
regression:
  thresholds:
    total_ms: 200
    recall_at_5: 0.02
```

This policy requires p95 latency at most 1,800 ms and allows a p95 increase
of up to 200 ms. Mean recall must reach 0.90 and may drop by at most 0.02.
Both bounds are inclusive. `statistics` selects `mean` (default), `median`,
`p50`, `p90`, `p95` or `p99` per metric for both runs and absolute checks.
Use the emitted metric name. Selecting p95 does not create `p95_latency_ms`.

Every named regression threshold requires a compatible comparison. **Other
shared metrics are still checked**, with zero tolerance by default. The
legacy `regression.max_metric_drop` supplies a fallback for these metrics
and requires at least one comparison when set. Prefer explicit tolerances
when units differ.

`POST /evaluation-runs/{run_id}/gate` requires a completed candidate and a
comparable active project baseline. For example, p95 of 2,010 ms with no
other violations returns HTTP 200 with this default response.

```json
{
  "passed": false,
  "violations": [
    {"metric": "total_ms", "actual": 2010, "required": "<= 1800", "category": "limit"}
  ]
}
```

Append `?include_outcome=true` to get `outcome`. A measured violation yields
`FAIL` even with other evidence gaps. Gaps alone yield `INCONCLUSIVE`.
Only `PASS` sets `passed` to true. Missing values have `actual: null`.
An empty policy is inconclusive. A statistic without candidate observations
creates an evidence gap, including when its metric name is misspelled.

## Current limitations

The gate expects one finite observation per case for each observed metric.
It checks run counters, evaluation errors, duplicate cases and matching
case IDs, evaluator names and versions for baseline metrics. A runner failure
prevents use of that run's aggregates. Candidate-only metrics can be assessed
against absolute bounds. The gate cannot detect an obligation absent from
both runs and the policy, verify effective runtime configuration, or establish
immutable suite identity. Decisions remain advisory and are not persisted.
See [target assessment rules](../context/evaluation-integrity.md#assess-technical-eligibility).

## Related

- Metric definitions: [`metrics.md`](metrics.md)
- API comparison endpoint: [`api.md`](api.md#comparisons)
