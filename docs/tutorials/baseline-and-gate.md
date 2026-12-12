# Baseline and Quality Gate

Promote an evaluation run as baseline, compare a candidate run, and evaluate
a quality gate policy.

Tasks 023–025 implement this workflow. Use deterministic test runs while live
judge credentials are unavailable; never promote mocked judge scores as a real
portfolio baseline.

## What you will do

1. Complete an evaluation run
2. Promote it as the project baseline
3. Run a candidate experiment against the same dataset
4. Compare candidate vs. baseline
5. Evaluate a quality gate policy and interpret PASS, FAIL or INCONCLUSIVE

## Prerequisites

- Completed [`first-evaluation.md`](first-evaluation.md)
- At least one baseline and one candidate run

## Promote and evaluate

Use a test project because promotion replaces its current baseline. Promote a completed run.

```bash
curl --fail-with-body -H 'Content-Type: application/json' \
  -d '{"evaluation_run_id":42,"created_by":"quality-owner"}' \
  http://localhost:8000/projects/1/baseline
```

Save
the [example policy](../reference/policies.md#quality-gate-policy-format)
in equivalent JSON as `quality-gate.json`. Compare the candidate and evaluate
the policy on compatible test runs.

```bash
curl --fail-with-body \
  'http://localhost:8000/evaluation-runs/52/compare/42?threshold=mrr=0.02'

curl --fail-with-body -H 'Content-Type: application/json' \
  --data-binary @quality-gate.json \
  "http://localhost:8000/evaluation-runs/52/gate?include_outcome=true"
```

Read `passed` and every violation. Review [current limitations](../reference/policies.md#current-limitations)
before interpreting these advisory results.

## Related

- Policy formats: [`../reference/policies.md`](../reference/policies.md)
- Task specs: [`../tasks/023-baseline-promotion.md`](../tasks/023-baseline-promotion.md),
  [`../tasks/024-regression-detector.md`](../tasks/024-regression-detector.md),
  [`../tasks/025-quality-gate.md`](../tasks/025-quality-gate.md)
