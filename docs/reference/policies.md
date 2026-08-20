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
  "regression": true
}
```

A regression policy defines `max_allowed_drop` per metric; a drop beyond
that threshold marks `regression: true`. Always return the full structured
comparison.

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

Gate evaluation returns `PASS`/`FAIL` plus structured violations, e.g.:

```json
{
  "passed": false,
  "violations": [
    { "metric": "p95_latency_ms", "actual": 2010, "required": "<= 1800" }
  ]
}
```

> **Warning:** Security gates are independent. A security regression (rising
> Attack Success Rate) must be able to fail the gate even if every other
> quality metric improved — Principle 15 in
> [`product.md`](../context/product.md#engineering-principles).

## Related

- Metric definitions: [`metrics.md`](metrics.md)
- API comparison endpoint: [`api.md`](api.md#comparisons)
