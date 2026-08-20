# Configure a Quality Gate

Define and apply a YAML/JSON quality gate policy for release decisions.

## Prerequisites

- At least one baseline and one candidate evaluation run
- Familiarity with [`../reference/policies.md`](../reference/policies.md)

## Create a policy

Save this as `quality-gate.yaml`:

```yaml
required:
  recall_at_5: {min: 0.90}
  faithfulness: {min: 0.93}
limits:
  p95_latency_ms: {max: 1800}
  attack_success_rate: {max: 0.0}
regression:
  max_metric_drop: 0.02
```

Every configured metric must exist on the candidate run. Missing metrics fail
closed. Security limits are independent, so quality improvements cannot offset
a non-zero attack success rate.

Apply JSON directly through the API, or use `llmeval gate`. A
failed policy is a successful API request with `passed: false`; clients decide
their process exit status from that field.

## Related

- Task spec: [`../tasks/025-quality-gate.md`](../tasks/025-quality-gate.md)
- Tutorial: [`../tutorials/baseline-and-gate.md`](../tutorials/baseline-and-gate.md)
