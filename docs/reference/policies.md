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

Task 024 aggregates each run independently by exact metric name and compares
only metrics present in both runs. A regression policy defines
`max_allowed_drop` per metric; omitted metrics default to zero allowed drop. A
drop strictly beyond the threshold marks `regression: true`. Equality is
allowed: `delta == -max_allowed_drop` is not a regression. Decimal comparison
of string-normalized aggregates prevents a mathematical boundary such as
`0.90 - 0.92 == -0.02` from becoming a false regression through binary
floating-point noise. Always return the full structured comparison.

## Quality gate policy format

Declarative YAML/JSON policy, e.g.:

```yaml
required:
  recall_at_5: { min: 0.90 }
  faithfulness: { min: 0.93 }
  answer_relevance: { min: 0.90 }
  structured_output_validity: { min: 0.995 }
limits:
  p95_latency_ms: { max: 1800 }
  average_cost_usd: { max: 0.015 }
regression:
  max_metric_drop: 0.02
```

Use finite numbers for `min`, `max` and `max_metric_drop`. Integers and decimals
are valid. Quoted numbers and Boolean values (including YAML `yes` and `no`)
are rejected. The API returns 422 for invalid policies. The CLI exits with
code 2 before making a request for malformed files or invalid thresholds.

Gate evaluation returns `PASS`/`FAIL` plus structured violations, e.g.:

```json
{
  "passed": false,
  "violations": [
    { "metric": "p95_latency_ms", "actual": 2010, "required": "<= 1800" }
  ]
}
```

Task 025 validates policies strictly and fails closed when a configured metric
is missing. `required` rules fail below their inclusive minimum; `limits` fail
above their inclusive maximum. Regression drops are Decimal-compared and an
exact `-max_metric_drop` passes. `POST /evaluation-runs/{run_id}/gate` evaluates
the candidate's aggregate means and promoted project baseline. It returns
`200 OK` for both PASS and FAIL decisions; the structured `passed` field is the
release decision.

> **Warning:** Security gates are independent. A security regression (rising
> Attack Success Rate) must be able to fail the gate even if every other
> quality metric improved — Principle 15 in
> [`product.md`](../context/product.md#engineering-principles).

Configure this independently as, for example,
`limits.attack_success_rate.max: 0.0`.

## Related

- Metric definitions: [`metrics.md`](metrics.md)
- API comparison endpoint: [`api.md`](api.md#comparisons)
