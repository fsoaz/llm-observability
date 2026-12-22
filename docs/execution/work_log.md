# Work Log

> **Audience:** Implementers and AI agents only.

Reverse-chronological log of notable work sessions on this project. Each
entry: date, summary, files touched. This is a narrative log, not a task
tracker — see [`current_task.md`](current_task.md) for what's active and
[`../tasks/`](../tasks/) for per-task status.

---

## 2026-12-22 — Engineering Squad v1.0.2 update

- **Objective** — Review the patch releases and update the project's framework
  pin and workflow guidance at the requester's direction.
- **Risk and scope** — Fast. The reversible documentation update covers
  `docs/standards/ai_agent_rules.md` and `docs/execution/work_log.md`.
- **Starting context** — `fsoaz/llm-observability`, `main`, base
  `6ff78a55a373a8ba84eae6c8a44928d2b9c57c08` with a clean worktree. Intake used
  the `v1.0.0` revision recorded in the [Fast pilot](#2026-12-19--engineering-squad-fast-pilot).
- **Candidate** — Local diff against that base. The guide pins `v1.0.2` at
  `1e321a422023baa00ba3239f1211d00b9a3f8b0a3c1383359cca7e3871fb5cd0` and
  retains handoff protocol `2.0`.
- **C1 / K1 — PASS.** `gh release view` and `gh api` confirmed the published
  release and tag commit. The documented activation command worked from the
  default checkout and an alternate checkout with a different HEAD. It failed
  before printing framework files for a missing checkout, missing tag, and
  mismatched tag.
- **C2 / K2 — PASS.** The pinned contract fixture runner passed all five
  fixtures, and `unittest` passed all 24 contract tests on Python 3.12. The
  bundled intake and paired validators accepted literal bracketed paths and
  rejected duplicate JSON fields in synthetic inputs.
- **C3 / K3 — PASS.** Compared the guidance with the pinned protocol and
  quality gates, verified local workflow links, and checked the scoped diff
  with `git diff --check`. [Task 019](current_task.md) still awaits live judge
  credentials.
- **Disposition** — Documentation acceptance passed with same-context review.
  Native Skill selection, independent review, and application checks were
  `NOT_RUN` for this documentation change.

---

## 2026-12-21 — Database fixture and quality gate maintenance

The user approved local implementation of the maintenance plan on main at
`3bdd1ceef6c255b400827d5138da9067028d04b6`. Explicitly read the pinned
Engineering Squad v1.0.0 skills. Task 019 remains pending credentials.

- Critical [DB-1 handoff](database-safety.json) covers the integration
  fixture, isolated safety tests, README and execution records. Independent
  [security review](review_notes.md) passed after corrections.
- Separate Fast fixes in `src/application/quality_gate.py`, the policy
  reference, CLI and gate unit tests and regression comparison API tests
  enforce numeric thresholds and handle malformed policy files. Invalid
  inputs stop before release decisions. Valid numeric boundaries still pass.
- [Local report and checks](test_evidence.md) cover the combined working
  tree. The user subsequently authorized local commits and a push to origin.

---

## 2026-12-19 — CI migration check

- **Objective** — Apply the full Alembic migration chain to the job's
  disposable PostgreSQL 17 database before pytest.
- **Risk** — Fast. The workflow applies existing migrations to a fresh CI
  service database and the change is reversible in Git.
- **Authority** — The requester replied “Approved” to the Engineering Squad
  assessment. Local edits cover the CI migration check and its documentation.
- **Starting context** — `fsoaz/llm-observability`, `main`, base
  `a617092f50285ad7b41397dc191e9e5f001e9de7` with the adoption edits present.
  Engineering Squad `v1.0.0` was read at the revision recorded in the
  [Fast pilot](#2026-12-19--engineering-squad-fast-pilot).
- **Allowed paths** — `.github/workflows/ci.yml`,
  `docs/how-to/run-from-ci.md`, and `docs/execution/work_log.md`.
- **Candidate** — The local diff adds the migration step, updates the
  [CI guide](../how-to/run-from-ci.md), and records this closeout.
- **C1 / K1 — PASS.** Workflow YAML inspection confirmed that the migration
  step uses the job service's `observability_test` database and precedes
  pytest. `alembic upgrade head` succeeded against a fresh container from
  `postgres:17-alpine`. `alembic current` reported
  `0008_create_baselines (head)` and the subsequent pytest run passed all
  207 tests on the same database.
- **C2 / K2 — PASS.** Ruff formatting and lint, strict mypy, CI guide link
  resolution, and diff whitespace checks passed. The scoped diff review
  confirmed that Task 019 remains pending and its files are untouched.
- **Disposition** — Local checks passed. GitHub Actions execution, native
  Skill selection, and independent review remain `NOT_RUN`.

---

## 2026-12-19 — Engineering Squad integration

- **Objective** — Make the pinned Engineering Squad workflow discoverable and
  repeatable from a fresh session in this repository.
- **Risk** — Fast. This is a local, reversible documentation change.
- **Authority** — The requester asked to integrate Squad mode into this project.
- **Starting context** — `fsoaz/llm-observability`, `main`, base
  `a617092f50285ad7b41397dc191e9e5f001e9de7`, with the Fast pilot edits already
  present. The [Fast pilot](#2026-12-19--engineering-squad-fast-pilot) records
  the workflow's original `v1.0.0` pin.
- **Allowed paths** — `AGENTS.md`, `docs/standards/ai_agent_rules.md`, and
  `docs/execution/work_log.md`.
- **Criteria and checks** — C1 / K1: start from `AGENTS.md`, resolve the workflow
  links, and exercise the documented release check with valid, missing, and
  mismatched inputs. C2 / K2: verify the mode and evidence rules against the
  pinned framework, inspect the scoped diff, and confirm Task 019 is untouched.

### Integration closeout

- **Candidate** — Local diff against the base above. Inspect with
  `git diff a617092 -- AGENTS.md docs/standards/ai_agent_rules.md docs/execution/work_log.md`.
- **C1 / K1 — PASS.** Eight workflow and pilot links resolved. The documented
  Bash block read the pinned Git objects using the sibling checkout and an
  isolated checkout with a different HEAD. The block rejected a missing
  checkout, a missing tag, and a mismatched tag before printing framework
  files. `gh api` confirmed the remote tag resolves to the same commit.
- **C2 / K2 — PASS.** Review against the pinned orchestration rules, quality
  gates, and handoff protocol confirmed the mode and evidence requirements.
  `git diff --check` passed. Only the allowed paths are modified and Task 019
  still awaits live judge credentials.
- **Disposition** — Documentation acceptance criteria met through explicit
  reads of pinned files and same-context review. Native Skill selection,
  independent review, formal handoff validation, and application checks were
  `NOT_RUN` for this documentation change.

---

## 2026-12-19 — Engineering Squad Fast pilot

- **Objective** — Pilot the Fast path by documenting when to use it and how to
  record the work in the existing project workflow.
- **Risk** — Fast. The local documentation change is clearly scoped and reversible.
- **Authority** — The requester approved the documentation pilot with
  “Approved” and authorized the assistant to apply the local edits with
  “Implement the plan.” Delivery operations are outside the approved scope.
- **Starting context** — `fsoaz/llm-observability`, `main`, base
  `a617092f50285ad7b41397dc191e9e5f001e9de7`, with a clean worktree. Engineering
  Squad `v1.0.0` resolves to
  `34661fc260c660f2c576df95f9426c0deb985d257aeca0f252043e2bc3240f95`.
- **Allowed paths** — `docs/standards/ai_agent_rules.md` and
  `docs/execution/work_log.md`.
- **Criteria** — C1: [pilot guidance](../standards/ai_agent_rules.md#engineering-squad-v100-pilot)
  reflects the pinned framework and repository rules. C2: the local diff is
  confined to the two allowed paths, with [Task 019](current_task.md) still pending.
- **Checks** — K1: resolve added Markdown links and compare guidance with
  framework and repository rules. K2: run `git diff --check` and inspect the
  diff, worktree status, and current task.

### Closeout

- **Candidate** — Uncommitted local diff against the base above. Inspect with
  `git diff a617092 -- docs/standards/ai_agent_rules.md docs/execution/work_log.md`.
  The two allowed paths are the only changed paths.
- **C1 / K1 — PASS.** All five added links resolved, including section anchors.
  Review against the pinned orchestration rules, quality gates, and handoff
  protocol confirmed the three modes and the project's governing instructions.
- **C2 / K2 — PASS.** `git diff --check` exited 0. Diff and worktree inspection
  confirmed the two-path scope and Task 019's pending status.
- **Disposition** — Documentation acceptance criteria met. The implementer
  performed the review in the same context. Independent review, pytest, Ruff,
  mypy, and formal handoff validation were `NOT_RUN` for this documentation-only
  Fast pilot.

---

## 2026-08-20 — Task 026: CLI

Implemented the installed `llmeval` console entrypoint with `run`, `compare`,
and `gate` commands over the HTTP API. Run validates project ownership,
comparison forwards repeated metric thresholds, and gate loads the same strict
YAML/JSON policy model as the service.

Exit codes are stable for CI: 0 for successful commands/passed gates, 1 for a
valid failed gate, and 2 for malformed invocation, policy/configuration errors,
or API failures. Added mocked-client parsing/delegation/exit tests and verified
the installed help output. All 207 tests, Ruff, mypy, lock resolution, and
whitespace checks pass.

Tasks 001–018 and 020–026 are complete. Task 019 remains externally pending
live judge credentials; no fake judge result was promoted or gated.

---

## 2026-08-20 — Task 025: QualityGate

Implemented strict YAML/JSON policy models and loading, inclusive required
minimums and maximum limits, Decimal-safe regression thresholds, and structured
PASS/FAIL decisions with named violations. Missing configured metrics fail
closed, and security metrics remain independent maximum limits.

Added a persisted run gate endpoint plus tests for large regression, required
and limit violations, security-only failure, missing metrics, exact boundary,
YAML/JSON loading, and stored PASS/FAIL API flows. Verified all 201 tests, Ruff,
mypy, and the updated offline lock.

Next: Task 026 — CLI.

---

## 2026-08-20 — Task 024: RegressionDetector

Implemented shared-metric regression detection over each run's independently
aggregated means. Per-metric allowed drops are configurable, omitted thresholds
default to zero, and Decimal boundary comparison deliberately treats an exact
allowed drop as non-regressive.

Added a persisted comparison endpoint that requires completed same-project,
same-dataset runs and verifies the supplied baseline is currently promoted.
Added unit and PostgreSQL API coverage for improvements, exact boundaries,
clear regressions, aggregate means, unshared metrics, invalid thresholds, and
persisted MRR comparison. Verified all 195 tests, Ruff, mypy, and whitespace
checks; no migration or dependency changed.

Next: Task 025 — QualityGate (not started).

---

## 2026-08-20 — Task 023: Baseline promotion

Implemented the immutable Baseline domain value, one-active-per-project
repository contract, PostgreSQL upsert persistence, migration `0008`, promotion
and lookup use cases, and project-scoped REST endpoints. Promotion accepts only
completed runs owned through an experiment by the target project; replacing a
baseline retains one active row and refreshes actor/time metadata.

Added unit and PostgreSQL API tests covering all non-completed statuses,
replacement, ownership mismatch, and missing resources. Verified 186 tests,
Ruff, mypy, migration upgrade/downgrade/upgrade, and Alembic metadata alignment.
The credential-deferred Task 019 run was not promoted.

Next: Task 024 — RegressionDetector (not started).

---

## 2026-08-20 — Task 022: AnswerRelevanceEvaluator

Implemented provider-independent answer relevance judgment at temperature 0.
The evaluator sends only the user request and answer, validates a strict 0–1
score plus bounded reason code, applies a configurable 0.8 default threshold,
and records complete judge provenance and token usage.

Added explicit same-case coverage proving a supported but evasive answer scores
1.0 on Faithfulness and 0.1 on Answer Relevance, plus direct, partial,
off-topic, no-answer, malformed-output, metadata, context-exclusion, and
threshold tests. Verified all 177 tests, Ruff, mypy, and whitespace checks; no
migration or dependency changed.

Next: resume Task 019's full persisted experiment now that both judge
evaluators exist.

---

## 2026-08-20 — Task 021: FaithfulnessEvaluator

Implemented provider-independent claim extraction and per-claim support
judgment at temperature 0. The evaluator scores supported claims divided by
total claims, uses a configurable pass threshold, and stores only claim text,
support flags, and validated context indices rather than judge reasoning.

Every result records provider, actual model, request ID, prompt/schema versions,
temperature, and token usage. Added mocked-provider tests for fully faithful,
partially faithful, unfaithful, claim-free, invalid-evidence, configuration, and
wire-temperature behavior. Verified all 166 tests, Ruff, mypy, and whitespace
checks; no migration or dependency changed.

Next: Task 022 — AnswerRelevanceEvaluator (not started; final evaluator needed
before Task 019 resumes).

---

## 2026-08-20 — Task 020: LLM judge provider abstraction

Added immutable structured judge request/response values and the
provider-agnostic `LLMJudgeProvider` protocol. Implemented a concrete OpenAI
Responses REST adapter with strict JSON Schema output, usage/reproducibility
metadata, environment-backed construction, and fail-closed contract parsing.

Added mocked HTTP tests for the exact request, structured response mapping,
usage fields, malformed output, configuration validation, and protocol
substitutability. No real provider call is made in standard tests and no new
dependency or migration was required.

Next: Task 021 — FaithfulnessEvaluator (not started; required before Task 019
can resume).

---

## 2026-08-20 — Task 019: Real retrieval phase

Rebuilt Enterprise RAG's 14-case fixture corpus in an isolated migrated and
seeded database through its real BGE-M3 indexing pipeline. Compared the real
`dense_only` top-5 baseline with the real `hybrid_rerank` final-5 candidate.

Recall@5, MRR, and NDCG@5 were 0.900 for both configurations; injection
exclusion was 1.000 for both. Reranking therefore produced no measured
retrieval benefit on the current ACL-filtered corpus. Recorded the complete
method, caveats, slice diagnosis, and comparison in
[`experiments/019-retrieval-phase.md`](experiments/019-retrieval-phase.md).

Task 019 remains in progress. Faithfulness, Answer Relevance, generation
latency, average cost, and platform persistence require Tasks 020–022, which
the original dependency ordering placed after this experiment. Next: Task 020
— LLM provider abstraction.

---

## 2026-08-20 — Task 018: Enterprise RAG regression dataset

Added the immutable `enterprise-rag-regression-v1` manifest from all 14 real
golden cases currently checked into the sibling Enterprise RAG project. The
manifest covers every roadmap category, preserves upstream case/suite and
execution metadata, and remains directly compatible with the bulk-case API.

Added schema and semantic contract tests plus a PostgreSQL-backed import test.
Documented validation, transactional import, provenance, and the deliberate
decision not to pad the source corpus to the 100-case target. Verified all 155
tests, Ruff, mypy, and whitespace checks. No migration or dependency changed.

Next: Task 019 — Execute first retrieval experiment (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 017: Enterprise RAG adapter

Implemented an authenticated Pull-mode HTTP adapter against Enterprise RAG's
real chat-event and persisted-query contracts. It maps authoritative answer,
retrieval/citation, latency, token/cached-token, cost, and groundedness fields
into application-agnostic execution traces without copying RAG logic.

Verified all 151 tests against the disposable PostgreSQL database, including a
real engine run backed by a realistically faked Enterprise RAG HTTP instance,
plus Ruff and mypy. Promoted `httpx` to a runtime dependency; no migration
changed.

Next: Task 018 — Enterprise RAG regression dataset (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 016: Aggregation service

Implemented independent per-metric aggregation with count, mean, median,
linearly interpolated p50/p90/p95/p99, and pass-based success rate. Added a
dedicated run-summary API endpoint while preserving raw result responses.

Verified all 147 tests against the disposable PostgreSQL database, including
hand-computed multi-metric distributions and the HTTP summary flow, plus Ruff
and mypy. No migration or dependency changed.

Next: Task 017 — Enterprise RAG adapter (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 015: Full evaluation API

Implemented synchronous `POST /evaluation-runs` plus run-detail and ordered
result endpoints. The API obtains an application runner and evaluator suite from
explicit app configuration, validates dataset/experiment ownership, executes
through the engine use case, and exposes durable per-case metrics.

Verified all 143 tests against the disposable PostgreSQL database, including a
complete HTTP flow across retrieval, structured-output, latency, and cost
evaluators, plus Ruff and mypy. No migration or dependency changed.

Next: Task 016 — Aggregation service (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 014: EvaluationEngine

Implemented Pull-mode evaluation orchestration from persisted test cases through
an injected application runner and evaluator suite. Results are bound to run and
case identities and persisted; evaluator failures become durable failed results
without aborting other evaluators, while fatal infrastructure failures fail the
run.

Verified all 140 tests against the disposable PostgreSQL database, including a
real Recall/MRR engine flow, plus Ruff and mypy. No migration, API route, or new
dependency changed.

Next: Task 015 — Full evaluation API (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 013: CostEvaluator

Implemented token-based USD cost evaluation with injected provider/model rates,
separate uncached-input, cached-input, and output charges, and optional reported
estimate diagnostics. Added request, successful-task, and dataset aggregates.

Verified 134 tests, including configuration swapping and every aggregate, plus
Ruff and mypy. No persistence, API, migration, or dependency changed.

Next: Task 014 — EvaluationEngine (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 012: LatencyEvaluator

Implemented configurable per-case latency evaluation for total, retrieval,
reranking, generation, tool, and validation timings. Added typed average and
linearly interpolated p50/p90/p95/p99 aggregation for one latency distribution.

Verified 117 tests, including a hand-computed percentile distribution, plus
Ruff and mypy. No persistence, API, migration, or dependency changed.

Next: Task 013 — CostEvaluator (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 011: StructuredOutputEvaluator

Implemented strict Pydantic structured-output validation over parsed objects or
raw JSON fallback. Results expose a binary validity metric, a deterministic
primary status, and all normalized errors without copying rejected values.

Verified 101 tests, including every required failure category, plus Ruff and
mypy. No persistence, API, migration, or dependency changed.

Next: Task 012 — LatencyEvaluator (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 010: NDCGEvaluator

Implemented binary-relevance NDCG@1/@3/@5/@10 using logarithmic discount and
ideal-DCG normalization. Duplicate retrieved IDs gain only once; empty
relevance or ranking scores zero; perfect normalized ranking passes.

Verified 91 tests, including hand-computed vectors, plus Ruff and mypy.

Next: Task 011 — StructuredOutputEvaluator (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 009: MRREvaluator

Implemented deterministic Mean Reciprocal Rank using the first relevant
retrieved position. No match and empty expected/retrieved inputs score zero;
any relevant result passes.

Verified 76 tests, Ruff, and mypy. No persistence or migration changed.

Next: Task 010 — NDCGEvaluator (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 008: RetrievalRecallEvaluator

Implemented deterministic Recall@1/@3/@5/@10 over unique expected document
IDs and top-K retrieved positions. Empty expected sets score 1.0, empty
retrieval with expected documents scores 0.0, and pass requires full recall.

Verified 70 tests, Ruff, and mypy. No persistence or migration changed.

Next: Task 009 — MRREvaluator (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 007: Implement evaluator abstraction

Implemented frozen `EvaluationCase` and `EvaluationResult` values, the async
application-agnostic `Evaluator` protocol, and the evaluation-results
PostgreSQL model/migration. No speculative evaluator registry was added.

Verified 48 tests, Ruff, mypy, migration `0007_create_evaluation_results`, and
Alembic metadata alignment.

Next: Task 008 — RetrievalRecallEvaluator (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 006: Implement EvaluationRun

Implemented the immutable EvaluationRun lifecycle, target validation, async
repository, and PostgreSQL migration. Domain logic rejects invalid transitions
and negative completion counts; persistence constrains statuses, timestamps,
counts, and indexed dataset/experiment references.

Verified 44 tests, Ruff, mypy, migration `0006_create_evaluation_runs`, and
Alembic metadata alignment.

Next: Task 007 — Implement evaluator abstraction (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 005: Implement Experiment

Implemented Experiment end to end with project validation, arbitrary nested
JSON configuration, reproducibility fields, async PostgreSQL repository,
migration, and create/list/detail APIs.

Verified 36 tests, Ruff, mypy, migration `0005_create_experiments`, and
Alembic metadata alignment.

Next: Task 006 — Implement EvaluationRun (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 004: Implement TestCase

Implemented TestCase validation, domain and repository contracts, single and
bulk creation use cases, PostgreSQL persistence, and REST single/bulk/list
routes. Bulk imports accept up to 1000 cases and commit in one transaction;
list requests support indexed `tag` filtering.

Verified all 31 tests, Ruff, mypy, migration `0004_create_test_cases`, Alembic
metadata alignment, the rebuilt Compose stack, and the live cases route.

Files touched: TestCase domain, application, persistence, API, migration,
unit/integration tests, and API/domain/execution documentation.

Next: Task 005 — Implement Experiment (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 003: Implement Dataset

Implemented versioned Dataset creation end to end: frozen domain entity,
repository contract, create/list/get use cases, async SQLAlchemy repository,
PostgreSQL JSONB model and migration, and REST create/list/detail endpoints.

Dataset versions are append-only, `(project_id, name, version)` is unique, and
new versions never update prior rows. Added unit and isolated PostgreSQL tests
for immutability, version creation, persistence, API behavior, missing
resources, and duplicate conflicts.

Verified all 20 tests, Ruff, mypy, migration `0003_create_datasets`, Alembic
metadata alignment, the rebuilt Compose stack, and live Dataset routes.

Files touched: Dataset-specific domain, application, persistence, API,
migration, tests, and API/domain/execution documentation.

Next: Task 004 — Implement TestCase (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 002: Implement Project domain

Implemented Project registration end to end: immutable domain entity,
repository contract, create/list/get use cases, async SQLAlchemy repository,
PostgreSQL model and migration, and REST create/list/detail endpoints.

Added unit tests and isolated PostgreSQL integration tests covering persistence,
API success paths, missing records, validation, and duplicate-slug conflicts.
Verified all 11 tests, Ruff, mypy, migration `0002_create_projects`, the rebuilt
Compose stack, and the live `/projects` route.

Files touched: Project-specific modules under `src/domain/`,
`src/application/`, `src/infrastructure/`, and `src/presentation/`; migration
and tests; API/domain/execution documentation.

Next: Task 003 — Implement Dataset (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-20 — Task 001: Bootstrap repository

Implemented the Python 3.12 FastAPI bootstrap with an environment-backed
configuration, `GET /health`, async API test, PostgreSQL Compose service,
async Alembic setup and empty initial revision, multi-stage image, and the
`uv`-managed lint/type/test workflow.

Verified both containers healthy, the health response over HTTP, migration
revision `0001_initial`, pytest, Ruff, and mypy.

Files touched: project and container configuration at the repository root,
`src/`, `tests/`, `migrations/`, and Task 001 workflow documentation.

Next: Task 002 — Implement Project domain (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-19 — Documentation architecture

Implemented Diátaxis-aligned documentation structure: reference docs
(metrics, API, domain model, evaluator contract, policies, glossary, CLI),
tutorials and how-to stubs, docs index, expanded README, documentation
standards, audience labels on internal docs, and single-source-of-truth
migration from conventions and architecture.

Files touched: `README.md`, `docs/README.md`, `docs/reference/*`,
`docs/tutorials/*`, `docs/how-to/*`, `docs/standards/documentation.md`,
`docs/standards/conventions.md`, `docs/standards/api_rules.md`,
`docs/standards/ai_agent_rules.md`, `docs/context/architecture.md`,
`docs/context/product.md`, `docs/execution/*`, `docs/tasks/*.md`,
`CHANGELOG.md`.

Next: Task 001 — Bootstrap repository (not started; see
[`current_task.md`](current_task.md)).

---

## 2026-08-19 — Populated docs/ scaffold

Filled in the pre-existing but empty `docs/` structure
(`context/`, `standards/`, `execution/`, `tasks/`) with content curated and
condensed from the project's full implementation plan, so the project is
understandable without needing the original spec document. No source code,
dependencies, or configuration were added — documentation only.

Files touched: `docs/context/product.md`, `docs/context/architecture.md`,
`docs/context/roadmap.md`, `docs/standards/ai_agent_rules.md`,
`docs/standards/api_rules.md`, `docs/standards/conventions.md`,
`docs/standards/testing.md`, `docs/execution/current_task.md`,
`docs/execution/review_notes.md`, `docs/execution/test_evidence.md`,
`docs/tasks/001-bootstrap-repository.md` through
`docs/tasks/026-cli.md` (26 files).

Next: Task 001 — Bootstrap repository (not started; see
[`current_task.md`](current_task.md)).

## Local Compose port exposure

Restricted the API and database host ports to IPv4 loopback and documented the
local trust boundary and Docker version caveat. Task 019 is independent.
