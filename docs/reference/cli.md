# CLI Reference

CI-compatible commands for evaluation workflows, implemented in Task 026.

The CLI calls the running API at `LLMEVAL_API_URL`, defaulting to
`http://localhost:8000`. Set `LLMEVAL_API_KEY` when the deployment expects an
`X-API-Key` header.

## Commands

### `llmeval run`

Run an evaluation for a project, dataset, and experiment.

```bash
llmeval run --project <project-id> --dataset <dataset-id> --experiment <experiment-id>
```

The CLI verifies the dataset and experiment belong to the supplied project,
then executes synchronously through `POST /evaluation-runs`. Success prints the
terminal run JSON and exits 0.

### `llmeval compare`

Compare a candidate run against a baseline.

```bash
llmeval compare --candidate <run_id> --baseline <run_id>
```

Add repeated per-metric thresholds when needed:

```bash
llmeval compare --candidate 52 --baseline 42 \
  --threshold faithfulness=0.02 \
  --threshold mrr=0.01
```

### `llmeval gate`

Evaluate a quality gate policy against a run.

```bash
llmeval gate <run_id> [--policy quality-gate.yaml]
```

The default policy path is `quality-gate.yaml`. YAML and JSON use the strict
format in [`policies.md`](policies.md#quality-gate-policy-format). The complete
decision JSON is printed even when the gate fails.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | `run`/`compare` succeeded, or quality gate passed |
| `1` | Quality gate evaluated successfully and failed |
| `2` | Malformed arguments, policy/configuration error, or API failure |

## Related

- How-to: [`../how-to/run-from-ci.md`](../how-to/run-from-ci.md)
- Task spec: [`../tasks/026-cli.md`](../tasks/026-cli.md)
- Policy format: [`policies.md`](policies.md)
