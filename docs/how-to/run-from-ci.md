# Run from CI

Execute evaluation, comparison, and quality gates from CI-compatible commands.

## Prerequisites

- Evaluation platform running and reachable from CI
- Baseline and candidate runs available

## Run a gate

Configure the API endpoint and keep credentials in the CI secret store:

```bash
export LLMEVAL_API_URL=https://evaluation.example.com
export LLMEVAL_API_KEY="$CI_LLMEVAL_API_KEY"
```

Run the candidate and gate its returned run ID. A minimal existing-run gate is:

```bash
llmeval gate 52 --policy quality-gate.yaml
```

Exit 0 passes, exit 1 is a valid failed release decision, and exit 2 means the
command, policy, configuration, or API execution failed. Preserve the printed
JSON as a CI artifact so violations remain reviewable.

> **Note:** Task 026 intentionally does not add a repository-specific GitHub
> Actions workflow. The command is now available for that separate integration.

## Related

- CLI reference: [`../reference/cli.md`](../reference/cli.md)
- Task spec: [`../tasks/026-cli.md`](../tasks/026-cli.md)
