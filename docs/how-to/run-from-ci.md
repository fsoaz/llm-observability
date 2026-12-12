# Run from CI

Execute evaluation, comparison, and quality gates from CI-compatible commands.

## Prerequisites

- Evaluation platform running and reachable from CI
- Baseline and candidate runs available

Use a protected endpoint for remote CI. The bundled API does not validate
`X-API-Key`. Follow the [security prerequisites](../context/security.md).
Treat the output as advisory and review [gate limitations](../reference/policies.md#current-limitations).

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

Exit 0 passes, exit 1 blocks approval on FAIL or INCONCLUSIVE, and exit 2 means the
command, policy, configuration, or API execution failed. Preserve the printed
JSON as a CI artifact so violations remain reviewable.

> **Note:** This repository's own GitHub Actions workflow
> (`.github/workflows/ci.yml`) runs formatting, linting, type checking, migration checks,
> pytest with coverage against PostgreSQL 17, builds and dependency auditing. Use `llmeval` as shown above in target AI
> application repositories to evaluate their candidates against a running evaluation
> platform instance.

## Related

- CLI reference: [`../reference/cli.md`](../reference/cli.md)
- Task spec: [`../tasks/026-cli.md`](../tasks/026-cli.md)
