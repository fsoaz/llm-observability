# Technical baseline — 2026-12-12

**Revision** `main` at `a617092f50285ad7b41397dc191e9e5f001e9de7`.
Local validation used a temporary copy of the working tree including pending
Markdown edits. Source, tests, lockfile, migrations, Dockerfile and CI matched
HEAD. The local package includes the working README. No fixes were applied.

**Result** Python and container builds passed. All executed repository tests
passed. The dependency audit failed and separate behavior checks reproduced
existing defects. Treat release assessments as advisory.

## Reproduction and results

Linux x86-64, CPython 3.12.14, uv 0.13.10. A clean offline sync lacked a cached
mypy wheel. Normal locked sync succeeded without changing the lockfile.
The lockfile SHA-256 was
`c9907baf1f6bbbb75cb523aca9fc4a47a1bc5ff75d66ebf6ded874b4358f647c`.

| Check | Command or method | Observed result |
|---|---|---|
| Lock and installation | `uv lock --check`, `uv sync --locked --python 3.12`, `uv pip check` | 42 resolved, 41 installed, compatible |
| Python packaging | `uv build --python 3.12 --out-dir ../artifacts` | 0.1.0 sdist and wheel built. Imported FastAPI from the wheel with installed dependencies and generated 16 OpenAPI paths. |
| Container build | `podman build --pull=missing --iidfile ../baseline-image-id .` | Local untagged image `1a4156481aa5` built with cached layers in a separate context containing the Dockerfile and its required inputs. No service started. |
| Formatting | `uv run --locked ruff format --check src tests migrations` | Ruff 0.16.3 passed, 114 files |
| Lint | `uv run --locked ruff check .` | Passed |
| Strict typing | `uv run --locked mypy src` | mypy 1.20.2 passed, 67 source files |
| CLI and migration metadata | `uv run --locked llmeval --help`, `uv run --locked alembic heads` | CLI loaded. Single head `0008_create_baselines`. No migration executed. |
| Local tests | `unset TEST_DATABASE_URL` then `uv run --locked pytest -ra --junitxml=../tests.xml` | pytest 8.4.2, 177 passed, 30 skipped, 0 failed in 3.00 s |
| Dependency audit | `uv audit --locked --python-version 3.12` | Exit 1, three OSV findings across 41 packages |

After sync, local quality checks ran offline with the uv cache disabled.
The [database fixture](../tests/integration/conftest.py) drops tables. The
database URL was deliberately unset to respect the non-destructive scope.
All 30 skips reported this one reason.

| Local test area | Passed | Skipped |
|---|---:|---:|
| Unit | 67 | 0 |
| Evaluators | 103 | 0 |
| Dataset contracts | 3 | 0 |
| Health | 1 | 0 |
| Integration | 3 | 30 |

The three local integration passes exercised the Enterprise RAG adapter's
contract and configuration without live services.

## CI evidence and gaps

[GitHub Actions run 47581390111](https://github.com/fsoaz/llm-observability/actions/runs/47581390111)
on 2026-12-05 succeeded at this exact commit. Its existing log reported
**207 passed in 4.48 s**. This is separate evidence for the PostgreSQL-backed
suite. No workflow was triggered for this assessment.

The [only workflow](../.github/workflows/ci.yml) validates pushes and pull
requests targeting main on Ubuntu 24.04 with Python 3.12 and PostgreSQL 17.
It runs locked sync, formatting, lint, strict typing and pytest. It does not
build distributions or images, audit dependencies, apply Alembic migrations,
run live AI evaluations or deploy. The fixture builds tables from ORM metadata,
so the green run cannot establish migration compatibility.

No local database-backed tests, live provider or cloud checks, deployment,
runtime container smoke test, migration upgrade or coverage measurement were
performed. The Python audit excludes OS packages, container layers, CI actions
and isolated build tooling. Remote exposure and actual exploitability are unknown.

## Dependency findings

These versions were already locked at HEAD. Severity is upstream advisory
severity. Exposure depends on deployment and usage. No compromise was observed
or tested. Dependency paths were checked against the non-development tree.

| Advisory | Severity | Scope at this revision | First fixed version reported |
|---|---|---|---|
| [certifi 2026.7.22 · CVE-2026-144304](https://github.com/certifi/python-certifi/security/advisories/GHSA-6q48-6c7w-9gw2) | Critical | Runtime via HTTPX. Trust bundle includes emSign roots associated with compromised intermediate keys. | 2026.10.18 |
| [Mako 1.4.1 · CVE-2026-102991](https://github.com/sqlalchemy/mako/security/advisories/GHSA-5639-2j2p-m4mx) | Moderate | Installed via Alembic. Advisory concerns Windows template path handling. The assessed environment is Linux. | 1.4.2 |
| [pytest 8.4.2 · CVE-2025-71176](https://github.com/advisories/GHSA-6w46-j5rx-g56g) | Moderate | Development and CI. Unix temporary directory handling matters on shared hosts. The [current constraint](../pyproject.toml) excludes pytest 9. | 9.0.3 |

## Pre-existing application behavior

Separate synthetic checks ran against unchanged application code. These are
reproduction observations outside pytest, not additional failed suite tests.
Severity below reflects engineering impact on release decisions.

| Impact | Reproduction | Observed behavior |
|---|---|---|
| High | [Regression detector](../src/application/regression_detector.py) with zero tolerance, one `total_ms` score per run, then the default gate | 1,000 → 800 ms failed as a regression. 1,000 → 1,500 ms passed. |
| High | [QualityGate](../src/application/quality_gate.py) with an empty policy, no metrics and no deltas | Returned `passed=true` and no violations. This isolates the policy service. The HTTP route separately requires an active baseline. |
| High for tail-latency decisions | [Aggregate](../src/application/aggregation.py) nine 100 ms samples and one 10,000 ms sample. Pass the mean as the [router](../src/presentation/api/routers/evaluation_runs.py) does, with no deltas. | Mean 1,090 ms passed a 1,800 ms maximum despite p95 ≈ 5,545 ms. A rule named `p95_latency_ms` failed as missing. This is a statistic-selection limitation. |
| Medium | [CLI](../src/presentation/cli.py) gate with a policy containing only `required: [` and a newline | Unhandled YAML parser traceback and exit 1 before HTTP. The [CLI contract](reference/cli.md#exit-codes) reserves 1 for failed gates and 2 for configuration errors. |

Other [technical debt](TECHNICAL_DEBT.md) includes incomplete evidence coverage,
configuration fidelity and mutable case membership. Those remain inspection
findings here. The [live experiment](execution/current_task.md) is blocked,
not a failed integration test.

## Recommended order and regression comparison

1. Prioritize the critical certifi update before external HTTPS evaluation.
   Review the moderate findings in the same dependency work, including pytest
   compatibility. Re-audit and rerun CI after any approved changes.
2. Before relying on release evidence, add independent failing examples for
   empty and incomplete evidence, directionality and statistic selection.
   Verify execution provenance with the approved consumer configuration.
3. Before unattended CI use, distinguish malformed policies from gate failures.
   Strengthen disposable database safeguards before database testing and add
   migration and packaging validation on isolated infrastructure.
4. Compare future revisions with the same commands, environment and test
   populations. Investigate new failures, additional skips and missing tests
   separately. Record the lock hash and audit date since advisories can change
   without a code change. Preserve this snapshot when documenting later fixes.
