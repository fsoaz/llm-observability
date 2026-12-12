# Test Evidence

> **Audience:** Implementers and AI agents only.

Command output / results proving each task's Definition of Done was met
(see [`../standards/ai_agent_rules.md`](../standards/ai_agent_rules.md#definition-of-done)).
One section per task, added when the task is actually implemented and
tested — do not pre-fill entries for work that hasn't happened yet.

## Format

```
## Task NNN — <title>
Date: <date>

$ uv run pytest -v
<relevant output / pass count>

$ uv run ruff check .
<result>

$ uv run mypy src
<result>
```

## P2 — Repository CI

2026-11-17 · Clean Linux source copy with Python 3.12.14 and a disposable
`postgres:17-alpine` database.

| Command | Result |
| --- | --- |
| `uv sync --locked` | `Installed 41 packages` |
| `uv run --locked ruff format --check src tests migrations` | `114 files already formatted` |
| `uv run --locked ruff check .` | `All checks passed!` |
| `uv run --locked mypy src` | `Success: no issues found in 67 source files` |
| `uv run --offline --locked pytest -q -ra` with `TEST_DATABASE_URL` | `207 passed in 32.48s`, including all database tests |
| `actionlint .github/workflows/ci.yml` | Exit 0 |

## Baseline remediation

2026-12-12, working tree based on `a617092`, Python 3.12, temporary locked
environment. [Original results](../TECHNICAL_BASELINE.md) preserved.
New `uv.lock` SHA-256
`ff67254cfa10aed815df3f11defd8b91d684867870e58a02b26d5d2b6df2bb5e`.

- `uv pip check` passed. `uv audit --locked --python-version 3.12` reported
  zero known vulnerabilities across 42 packages, down from three findings.
- Locked Ruff formatting (115 files), lint and strict mypy (67 files) passed.
- On fresh memory-backed PostgreSQL 17, `alembic upgrade head` reached
  `0008_create_baselines` and `alembic check` found no pending operations.
- `uv run --locked coverage run --branch --source=src -m pytest -ra --tb=short`
  passed all 231 tests, none skipped. AnyIO emitted one pytest 10 deprecation
  warning for `CallSpec2`. `coverage report` gave 88% combined coverage.
  No test schemas or rows in `public.projects` remained after the suite.
- `uv build` produced the 0.1.0 sdist and wheel. Podman built untagged image
  `372113b8f395` using only Dockerfile inputs. No remote CI, live provider,
  cloud deployment or existing database was used for this verification.

### Final validation

2026-12-12 · Same working tree base and lock hash. Ruff, mypy, Alembic,
Python builds, Podman build and locked audit passed again. Without PostgreSQL
200 tests passed and 31 skipped. With disposable PostgreSQL 17 all 231 passed,
88% combined coverage, one AnyIO warning. The baseline's 207 passes came
from earlier remote CI. The changed workflow has only been checked locally.
A targeted credential scan found no matches. No dedicated secret scanner ran.

**Outside pytest**, two synthetic completed one-case runs with matching
case and evaluator identity dropped from MRR 1.0 to 0.0. Passing
`{"regression":{"thresholds":{"mrr":true}}}` through `QualityGatePolicy.model_validate`
and `QualityGate.evaluate_runs` returned PASS, identical to numeric 1.
Tolerance 0.02 returned FAIL. Expected rejection at policy parsing.
[Finding B-01](review_notes.md#b-01) remains open.

## Task 026 — CLI
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
207 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 67 source files

$ uv run --offline llmeval --help
usage: llmeval [-h] {run,compare,gate} ...

$ git diff --check
(no output)
```

## Task 025 — QualityGate
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
201 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 66 source files
```

## Task 024 — RegressionDetector
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
195 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 65 source files

$ git diff --check
(no output)
```

## Task 023 — Baseline promotion
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
186 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 64 source files

$ uv run --offline alembic upgrade head
Running upgrade 0007_create_evaluation_results -> 0008_create_baselines

$ uv run --offline alembic downgrade 0007_create_evaluation_results
Running downgrade 0008_create_baselines -> 0007_create_evaluation_results

$ uv run --offline alembic upgrade head && uv run --offline alembic check
No new upgrade operations detected.

$ git diff --check
(no output)
```

## Task 022 — AnswerRelevanceEvaluator
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
177 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 59 source files

$ git diff --check
(no output)
```

## Task 021 — FaithfulnessEvaluator
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
166 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 58 source files

$ git diff --check
(no output)
```

## Task 020 — LLM judge provider abstraction
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
160 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 57 source files

$ git diff --check
(no output)
```

## Task 019 — Retrieval phase
Date: 2026-08-20

```text
$ uv run python -m evals.harness.run --load-corpus --strategy dense_only --top-k 5 --verbose
14 real cases; Recall@5 0.900; MRR 0.900; NDCG@5 0.900;
injection exclusion 1.000

$ uv run python -m evals.harness.run --strategy hybrid_rerank --top-k 5 --verbose
14 real cases; Recall@5 0.900; MRR 0.900; NDCG@5 0.900;
injection exclusion 1.000
```

Full method and limitations:
[`experiments/019-retrieval-phase.md`](experiments/019-retrieval-phase.md).
Task 019 is not marked complete because Tasks 020–022 must provide the pending
judge/generation metrics and the final persisted platform runs.

## Task 018 — Enterprise RAG regression dataset
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run --offline pytest -q
155 passed

$ uv run --offline ruff check .
All checks passed!

$ uv run --offline mypy src
Success: no issues found in 54 source files

$ git diff --check
(no output)
```

## Task 017 — Enterprise RAG adapter
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
151 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 54 source files
```

## Task 016 — Aggregation service
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
147 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 52 source files
```

## Task 015 — Full evaluation API
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
143 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 51 source files
```

## Task 014 — EvaluationEngine
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
140 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 49 source files
```

## Task 013 — CostEvaluator
Date: 2026-08-20

```text
$ uv run pytest -q
115 passed, 19 skipped (134 total)

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 47 source files
```

## Task 012 — LatencyEvaluator
Date: 2026-08-20

```text
$ uv run pytest -q
98 passed, 19 skipped (117 total)

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 46 source files
```

## Task 011 — StructuredOutputEvaluator
Date: 2026-08-20

```text
$ uv run pytest -q
82 passed, 19 skipped (101 total)

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 45 source files
```

## Task 001 — Bootstrap repository
Date: 2026-08-20

```text
$ uv run pytest -v
1 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 7 source files

$ uv run alembic upgrade head
Running upgrade  -> 0001_initial

$ uv run alembic current
0001_initial (head)

$ podman compose --env-file .env.example ps
postgres  healthy
api       healthy

$ curl -sS -D - http://localhost:8000/health
HTTP/1.1 200 OK
{"status":"ok"}
```

## Task 002 — Implement Project domain
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -v
11 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 19 source files

$ uv run alembic upgrade head
Running upgrade 0001_initial -> 0002_create_projects

$ curl -sS -D - http://localhost:8000/projects
HTTP/1.1 200 OK
[]
```

## Task 003 — Implement Dataset
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -v
20 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 24 source files

$ uv run alembic upgrade head
Running upgrade 0002_create_projects -> 0003_create_datasets

$ uv run alembic check
No new upgrade operations detected.

$ curl -sS -D - http://localhost:8000/datasets/999999
HTTP/1.1 404 Not Found
{"detail":"Dataset not found"}
```

## Task 004 — Implement TestCase
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -v
31 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 29 source files

$ uv run alembic upgrade head
Running upgrade 0003_create_datasets -> 0004_create_test_cases

$ uv run alembic check
No new upgrade operations detected.

$ curl -sS -D - http://localhost:8000/datasets/999999/cases
HTTP/1.1 404 Not Found
{"detail":"Dataset 999999 not found"}
```

## Task 005 — Implement Experiment
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
36 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 34 source files

$ uv run alembic upgrade head
Running upgrade 0004_create_test_cases -> 0005_create_experiments

$ uv run alembic check
No new upgrade operations detected.
```

## Task 008 — RetrievalRecallEvaluator
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
70 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 42 source files
```

## Task 009 — MRREvaluator
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
76 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 43 source files
```

## Task 010 — NDCGEvaluator
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
91 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 44 source files
```

## Task 007 — Implement evaluator abstraction
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
48 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 40 source files

$ uv run alembic upgrade head
Running upgrade 0006_create_evaluation_runs -> 0007_create_evaluation_results

$ uv run alembic check
No new upgrade operations detected.
```

## Task 006 — Implement EvaluationRun
Date: 2026-08-20

```text
$ TEST_DATABASE_URL=postgresql+asyncpg://.../llm_observability_test uv run pytest -q
44 passed

$ uv run ruff check .
All checks passed!

$ uv run mypy src
Success: no issues found in 38 source files

$ uv run alembic upgrade head
Running upgrade 0005_create_experiments -> 0006_create_evaluation_runs

$ uv run alembic check
No new upgrade operations detected.
```

## Local Compose port exposure

Podman 6.2.1 with podman-compose 1.6.0 rendered the two IPv4 loopback
publications. Running containers published exactly 127.0.0.1:8000 (API) and
127.0.0.1:5432 (PostgreSQL). Host-side health, Alembic upgrade to 0008, and
GET /projects succeeded. TCP connections from the host to both ports on each
of its two LAN IPv4 addresses failed. Peer reachability and Docker Engine
behavior were unverified. Locked Ruff format, Ruff lint and mypy passed.
Pytest passed all 207 tests with a separate disposable PostgreSQL 17 database.
