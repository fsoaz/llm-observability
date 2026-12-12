# Configure a Quality Gate

Define and apply a YAML/JSON quality gate policy for release decisions.

## Prerequisites

- At least one baseline and one candidate evaluation run
- Familiarity with [`../reference/policies.md`](../reference/policies.md)

## Create a policy

Copy the [example policy](../reference/policies.md#quality-gate-policy-format)
to `quality-gate.yaml`. Inspect the candidate summary first. The example
limits **p95** `total_ms`. Check the [current limitations](../reference/policies.md#current-limitations)
before interpreting any regression.

Apply JSON directly through the API, or use `llmeval gate`. A
FAIL or INCONCLUSIVE decision is a successful API request with `passed: false`; clients decide
their process exit status from that field.

## Related

- Task spec: [`../tasks/025-quality-gate.md`](../tasks/025-quality-gate.md)
- Tutorial: [`../tutorials/baseline-and-gate.md`](../tutorials/baseline-and-gate.md)
