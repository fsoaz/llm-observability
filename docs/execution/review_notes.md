# Review Notes

> **Audience:** Implementers and AI agents only.

Findings from code-review passes on completed tasks. One section per
reviewed task, added when a review actually happens — do not pre-fill
entries for work that hasn't been reviewed yet.

## Format

```
## Task NNN — <title>
Reviewed: <date>
Reviewer: <human or agent>

### Blockers
- ...

### Nits
- ...

### Resolution
- ...
```

## Baseline remediation

2026-12-12 · Implementation self-review

Checked compatibility of the default Boolean response, CLI exits and signed
deltas. Added explicit checks for an empty policy with worsening observations
and a misspelled statistic target. Both are inconclusive. The HTTP test uses
nine 100 ms samples and one 10,000 ms sample. The mean of 1,090 ms meets
the 1,800 ms limit while interpolated p95 of 5,545 ms violates it.

[Remaining risks](../TECHNICAL_DEBT.md) include missing runtime provenance
and incomplete definition of measurement obligations. Owner acceptance and
live evaluation remain separate from [local verification](test_evidence.md#baseline-remediation).

### B-01

**High · Open · Blocks remediation acceptance.** The new per-metric
[threshold field](../../src/application/quality_gate.py) coerces Boolean
`true` to `1.0`. See the [run-level reproduction](test_evidence.md#final-validation).
Older numeric fields also use coercive parsing. Review them in the same fix.

Proposed exit criteria after scope approval:

- Reject both Booleans for thresholds, global tolerance, minima and maxima.
  Preserve valid numeric zero, integer and fractional boundaries.
- Add domain, HTTP (422) and CLI (exit 2 before HTTP) regression tests.
- Repeat the PostgreSQL-backed suite, lint, types, builds and focused review.
  Record results before seeking acceptance.

## Task 026 — CLI
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed all commands delegate to public HTTP contracts and print complete
  JSON rather than reimplementing evaluation logic.
- Confirmed run validates dataset/experiment project ownership before execution.
- Confirmed gate PASS, gate FAIL, malformed invocation, and client/configuration
  failure produce exit codes 0, 1, 2, and 2 respectively.
- Confirmed comparison accepts array responses and repeated metric thresholds.
- Confirmed no GitHub Actions workflow was added before a separate authorized
  CI integration task.

## Task 025 — QualityGate
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed required and limit boundaries are inclusive and missing configured
  metrics fail closed.
- Confirmed regression equality passes through Decimal comparison while larger
  drops name the specific metric in a structured violation.
- Confirmed Attack Success Rate can fail independently when every quality
  minimum passes.
- Confirmed the API returns HTTP success for both policy outcomes and leaves the
  release decision in `passed`, enabling correct CLI exit mapping.

## Task 024 — RegressionDetector
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed metrics aggregate independently and only exact-name intersections
  appear in the comparison.
- Confirmed `delta == -max_allowed_drop` is non-regressive through Decimal
  comparison, including the binary-sensitive `0.90 - 0.92` case.
- Confirmed candidate and baseline must be completed, share project/dataset,
  and reference the project's promoted baseline before results are read.
- Confirmed invalid, duplicate, negative, and non-finite thresholds fail closed.
- Confirmed the persisted API test observes a real stored MRR drop and changes
  regression state only when the configured boundary changes.

## Task 023 — Baseline promotion
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed every non-completed status is rejected before persistence.
- Confirmed run ownership is derived through the persisted experiment and
  cannot be asserted by the request body.
- Confirmed PostgreSQL conflict handling atomically replaces the single active
  project row and integration coverage observes the replacement through GET.
- Confirmed the migration round-trips and matches ORM metadata.
- Confirmed only deterministic test runs were promoted; Task 019's incomplete
  real comparison remains externally pending and unpromoted.

## Task 022 — AnswerRelevanceEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed the judge input excludes retrieved contexts and the prompt forbids
  factual-correctness or faithfulness scoring.
- Confirmed strict validation rejects out-of-range scores, unknown reason codes,
  coercible strings, and unexpected explanation fields.
- Confirmed the same supported-but-evasive answer scores Faithfulness 1.0 and
  Answer Relevance 0.1 in one test, proving the metrics remain independent.
- Confirmed every result records provider/model/request identity,
  prompt/schema versions, temperature 0, and token usage.

## Task 021 — FaithfulnessEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed the score is derived locally from validated support Booleans rather
  than trusting a judge-supplied aggregate.
- Confirmed the strict response schema offers no chain-of-thought or free-form
  explanation field and retains only concise claim/evidence references.
- Confirmed temperature 0 is present in both the provider request and recorded
  result metadata.
- Confirmed provider/model/request identity, prompt/schema versions, and all
  usage fields appear on every successful evaluator result.
- Confirmed out-of-range context references and evidence on unsupported claims
  fail closed instead of corrupting claim-level diagnostics.

## Task 020 — LLM judge provider abstraction
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed evaluator-facing types and the protocol contain no OpenAI imports.
- Confirmed the adapter requests strict JSON Schema output and accepts exactly
  one valid JSON object rather than silently selecting ambiguous content.
- Confirmed response metadata retains provider, actual model, request ID, and
  token usage needed for reproducibility and later cost evaluation.
- Confirmed credentials remain environment-backed and mocked tests inspect the
  authorization/request contract without making real API calls.

## Task 018 — Enterprise RAG regression dataset
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed the manifest mirrors all 14 upstream golden IDs exactly once and
  records their source suite and execution-specific metadata.
- Confirmed every case has exactly one primary roadmap category and all six
  required categories have coverage.
- Confirmed abstention cases have neither expected output nor positive context,
  while the adversarial exclusion expectation remains explicit in metadata.
- Confirmed the checked-in artifact validates against the live bulk API schema
  and imports atomically through a PostgreSQL-backed integration test.
- Accepted the task specification's curated-set exception: creating 86
  synthetic cases solely to meet the numerical target would weaken the first
  real baseline and violate the explicit no-padding requirement.

## Task 001 — Bootstrap repository
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed the diff contains only bootstrap implementation, tests, and
  corresponding documentation updates.
- Confirmed no secrets, premature architecture folders, or CI workflows were
  added.

## Task 002 — Implement Project domain
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed API, application, domain, and persistence responsibilities remain
  separated without adding abstractions unrelated to Project.
- Confirmed PostgreSQL uses an identity key, timezone-aware timestamps,
  lowercase identifiers, constraints, and a unique indexed slug.
- Confirmed integration tests use a dedicated test database and recreate the
  schema per test.

## Task 003 — Implement Dataset
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed Dataset is append-only across the domain, repository, and API;
  creating a version inserts a distinct row and no update path exists.
- Confirmed the schema uses an identity key, indexed project foreign key,
  composite version uniqueness, timezone-aware timestamp, and JSONB metadata.
- Kept JSONB unindexed because Task 003 defines no metadata query operation;
  an unused GIN index would add write/storage cost without serving a query.
- Confirmed all database integration cases recreate schema in the dedicated
  test database.

## Task 004 — Implement TestCase
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed bulk imports use one SQLAlchemy transaction instead of per-case
  commits.
- Confirmed the dataset foreign key and JSONB tags are indexed, with the GIN
  index represented in both SQLAlchemy metadata and Alembic.
- Confirmed validation covers required input, list contents, duplicate tags,
  missing datasets, and bulk size bounds.

## Task 005 — Implement Experiment
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed arbitrary nested configuration round-trips through API and JSONB.
- Confirmed the project foreign key is indexed and required reproducibility
  strings are constrained.
- Kept configuration unindexed because no configuration-query endpoint exists.

## Task 006 — Implement EvaluationRun
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed invalid lifecycle transitions fail in the domain before persistence.
- Confirmed database checks independently enforce statuses, timestamp/state
  consistency, and non-negative bounded counts.
- Confirmed both foreign keys are indexed and update transactions contain only
  the state write and commit.

## Task 007 — Implement evaluator abstraction
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed evaluator inputs contain no application/provider identity.
- Confirmed mutable defaults are isolated and value objects are frozen.
- Confirmed result foreign keys are indexed and required at persistence time.
- Confirmed no unused registry or plugin abstraction was introduced.

## Task 008 — RetrievalRecallEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed all supported K values cover all, none, empty expected, and empty
  retrieved cases.
- Confirmed results use top-K positions and unique document IDs.
- Confirmed the evaluator satisfies the application-agnostic protocol without
  a registry or external dependency.

## Task 009 — MRREvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed ranking is one-based and stops at the first relevant result.
- Confirmed no-match and empty-list behavior returns zero without exceptions.
- Confirmed details expose the first relevant rank and the evaluator satisfies
  the shared protocol.

## Task 010 — NDCGEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed two partial-ranking expectations are independently hand-computed.
- Confirmed ideal DCG, top-K truncation, empty inputs, and duplicate document
  handling keep scores within the normalized range.
- Confirmed graded relevance remains explicitly deferred.

## Task 011 — StructuredOutputEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed strict validation rejects coercible wrong types while accepting
  normal JSON enum values for parsed and raw inputs.
- Confirmed every validation error is retained with a stable category and path,
  and rejected input values are not copied into result details.
- Confirmed parsed structured output takes precedence over raw output and no
  dependency, API, or persistence surface was added.

## Task 012 — LatencyEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed the evaluator emits one independently named timing metric per call,
  preserving the existing single-result evaluator contract.
- Confirmed all six supported dimensions reject missing, Boolean, non-numeric,
  negative, and non-finite measurements.
- Confirmed average and linearly interpolated percentiles match a hand-computed
  distribution and remain separate from Task 016's general aggregation service.

## Task 013 — CostEvaluator
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed provider prices exist only in injected configuration and swapping a
  table changes the computed result without evaluator code changes.
- Confirmed cached tokens are not double charged and cannot exceed total input;
  all usage, rates, reported estimates, and computed costs are finite and
  non-negative.
- Confirmed dataset total, per-request, and per-successful-task aggregates are
  independently tested, including invalid denominators.

## Task 014 — EvaluationEngine
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed application execution shaping is independent of evaluator and
  provider identity and remains reusable by a future Push-mode ingestion path.
- Confirmed evaluator exceptions persist sanitized evaluator-specific failures
  and do not prevent subsequent evaluators or cases from completing.
- Confirmed runner failures count at case level, fatal persistence failures mark
  the run failed, and successful results retain run/test-case identities.
- Confirmed the PostgreSQL integration path executes real Recall and MRR
  evaluators and reads both results back from the repository.

## Task 015 — Full evaluation API
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed run creation validates target existence/ownership before execution
  and returns a terminal run from the dedicated application use case.
- Confirmed missing runner/evaluator configuration returns 503 before creating
  misleading empty runs, while configuration remains adapter-agnostic.
- Confirmed the full PostgreSQL-backed HTTP flow persists and returns retrieval,
  structured-output, latency, and cost results in stable order.
- Confirmed a normal failed metric remains distinct from application-case or
  run failure and is returned intact for later aggregation and gates.

## Task 016 — Aggregation service
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed grouping uses exact metric names and first-seen order, with no
  cross-metric blended score.
- Confirmed mean, median, and linearly interpolated p50/p90/p95/p99 match
  independently hand-computed multi-metric distributions.
- Confirmed success rate derives from each group's `passed` flags and a failed
  NDCG metric does not affect any other summary.
- Confirmed singleton, empty-run, missing-run, and non-finite-score behavior is
  explicit and tested through unit or API coverage.

## Task 017 — Enterprise RAG adapter
Reviewed: 2026-08-20
Reviewer: Codex

### Blockers

- None.

### Nits

- None.

### Resolution

- Confirmed request/response models match the sibling Enterprise RAG repository's
  checked-in OpenAPI and implementation rather than an invented wire contract.
- Confirmed the adapter calls only chat/query endpoints and copies no retrieval,
  permission, reranking, generation, citation, or groundedness logic.
- Confirmed authentication requires exactly one Bearer or local dev-user mode;
  secrets stay environment-backed and malformed upstream contracts fail closed.
- Confirmed a PostgreSQL-backed engine run receives populated generation,
  retrieval, citation, latency, usage, cost, and verdict fields through a
  realistically faked HTTP server.

## Local Compose port exposure

Both services previously published on all host interfaces. The quickstart runs
Alembic on the host, so both ports require loopback publication. P1 remediation
priority reflects the local-development baseline. Remote severity is provisional.
