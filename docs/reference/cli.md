# CLI Reference

CI-compatible commands for evaluation workflows. Planned for **Milestone 8**
(Task 026).

> **Note:** Not implemented yet. Commands below match the Task 026 spec.

## Commands

### `llmeval run`

Run an evaluation for a project, dataset, and experiment.

```bash
llmeval run --project <project> --dataset <dataset> --experiment <experiment>
```

### `llmeval compare`

Compare a candidate run against a baseline.

```bash
llmeval compare --candidate <run_id> --baseline <run_id>
```

### `llmeval gate`

Evaluate a quality gate policy against a run.

```bash
llmeval gate <run_id>
```

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Quality gate passed |
| `1` | Quality gate failed |
| `2` | Execution or configuration failure |

## Related

- How-to: [`../how-to/run-from-ci.md`](../how-to/run-from-ci.md)
- Task spec: [`../tasks/026-cli.md`](../tasks/026-cli.md)
- Policy format: [`policies.md`](policies.md)
