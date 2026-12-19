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

> **Note:** This repository's own GitHub Actions workflow
> ([`ci.yml`](../../.github/workflows/ci.yml)) runs formatting, linting, and type
> checking, then applies Alembic migrations to a disposable PostgreSQL 17
> database before running pytest. Use `llmeval` as shown above in target AI
> application repositories to gate their releases against a running evaluation
> platform instance.

## Related

- CLI reference: [`../reference/cli.md`](../reference/cli.md)
- Task spec: [`../tasks/026-cli.md`](../tasks/026-cli.md)
