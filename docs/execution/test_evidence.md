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

## DB-1 and quality gate maintenance — 2026-12-21

On Python 3.12.14 with the locked environment, a fresh disposable PostgreSQL
17 container and the final local code, all commands below exited 0.

| Command | Result |
| --- | --- |
| `uv run --locked ruff format --check src tests migrations` | 115 files formatted |
| `uv run --locked ruff check .` | Passed |
| `uv run --locked mypy src` | 67 files passed |
| `uv run --locked alembic upgrade head` | Applied on fresh database, rerun succeeded |
| `uv run --locked pytest -ra` | 242 passed, zero skipped |

The first run passed 224 tests before review corrections and gate changes.
Final coverage includes 21 fixture tests, HTTP 422 for a Boolean security
limit, integer thresholds, and CLI exit 2 without a request on invalid input.
The disposable container was stopped after testing.

### DB-1 local execution report

The [handoff](database-safety.json) and fixture changes are identified below
by Git revision. The combined test run also includes the separate policy
changes in `397da25`. Execution records follow in a documentation commit.

```json
{
  "protocol_version": "2.0",
  "task_id": "DB-1",
  "handoff_revision": "1a51ca30e2866555d50a73bf91f03d78a2e5f23a",
  "result_commit": "e0ffbed3901cb655477ba38c14071c4486bd9bad",
  "status": "completed",
  "checks": [
    {"id": "Ruff", "status": "PASS", "evidence": "Format and lint passed above"},
    {"id": "mypy", "status": "PASS", "evidence": "67 files passed"},
    {"id": "PostgreSQL 17 pytest", "status": "PASS", "evidence": "242 passed"},
    {"id": "Independent security review", "status": "PASS", "evidence": "See DB-1 in review_notes.md"}
  ],
  "acceptance_evidence": [
    {"id": "C1", "status": "PASS", "evidence": "Unsafe targets rejected before engine creation, unset target skipped"},
    {"id": "C2", "status": "PASS", "evidence": "Setup and teardown mismatch tests prevent DDL"}
  ],
  "findings": [
    {"severity": "high", "description": "Implicit host or port could inherit another target", "resolved": true}
  ],
  "blockers": [],
  "deviations": [],
  "changed_paths": [
    "docs/execution/database-safety.json", "README.md",
    "tests/integration/conftest.py", "tests/unit/test_database_safety.py"
  ]
}
```
