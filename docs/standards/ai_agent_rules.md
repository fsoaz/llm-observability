# AI Agent Working Rules

> **Audience:** Implementers and AI agents only.

These rules govern how any agent (or human) implements tasks on this
project. They exist to keep a rapidly-evolving evaluation codebase simple
and reviewable, per [`../context/product.md`](../context/product.md#engineering-principles)
principles 1, 8, 9, and 10 in particular.

## Scope and authority

Act as an engineering partner. Investigate independently, challenge assumptions
with evidence and distinguish observations, interpretations, proposals and owner
decisions. Trace the plan to acceptance criteria. Within an approved scope,
implement, test, update related docs, validate and fix defects introduced by
the change. Report material conflicts before proceeding with affected work.

Keep one active numbered implementation task unless authorized otherwise.
Obtain owner approval for scope, active task or roadmap changes, consequential
architecture or dependency decisions, unrelated refactoring, destructive data
operations, paid calls, cloud changes and releases. Discovery of a defect alone
does not authorize its repair. Record significant out-of-scope findings through
the agreed process. Distinguish severity in a supported environment from
scheduling priority. A deferred capability alone is not a defect.

Use the GitHub CLI for GitHub work. Prefer short-lived `fs/` branches over
direct changes on `main` and one coherent change per PR. Review and run
applicable checks before merge. Prefer squash merging unless individual commits
carry useful history. Obtain explicit authorization for commits, pushes, merges,
repository protection changes and other consequential Git operations.

## Working process, per task

1. Inspect current repository state before writing anything.
2. Identify the relevant architecture — don't assume, check.
3. State which files need modification before touching them.
4. Implement the smallest coherent change that satisfies the task.
5. Write or update tests alongside the change, not after.
6. Run the relevant tests.
7. Run linting/type checking where applicable.
8. Fix failures before continuing to the next thing.
9. Summarize completed work and remaining risks.

## Hard constraints

- **Do not generate dozens of placeholder files without implementation.**
  A folder with no code in it is not a deliverable.
- **Do not create unused abstractions.** No interface, base class, or
  plugin registry without a concrete reason or a likely second
  implementation.
- **Do not over-engineer Clean Architecture boundaries** around evaluation
  logic that changes quickly — simplicity beats layering for its own sake.
- **Do not refactor unrelated code during feature work.** A task's diff
  should be explainable by the task alone.
- **Prefer small commits/tasks that could reasonably be reviewed
  independently.**

## Definition of Done

For an implementation task, require all of the following.

- Implementation is finished.
- Unit tests exist.
- Integration tests are added when appropriate.
- Tests pass.
- Ruff passes.
- mypy passes for affected code.
- Public API behavior is documented in [`../reference/`](../reference/).
- Migrations are included for DB changes.
- No secret is committed.
- Architecture boundaries remain intact.
- Existing behavior is not broken.
- README or docs are updated in the same PR if behavior or workflow
  changes — see [`documentation.md`](documentation.md#definition-of-done-documentation).

Record test-run evidence in
[`../execution/test_evidence.md`](../execution/test_evidence.md) and any
review findings in [`../execution/review_notes.md`](../execution/review_notes.md).

## Review and maturity

Review the actual diff against scope and acceptance criteria. Check correctness,
architecture, evaluation integrity, confidentiality, failure handling, transaction
boundaries, compatibility, tests, simplicity and documentation. Resolve blocking
findings within scope and rerun affected checks. Report remaining blockers,
assumptions, skipped checks and unverified claims. For documentation alone,
check links, examples and consistency and report code checks omitted.

Use a separate AI review when justified for substantial changes. Distinguish
self-review, AI review, independent external review and owner acceptance.
The owner retains final acceptance and risk decisions.

Report each applicable claim separately with evidence.

| Claim | Evidence |
|---|---|
| Implemented | Approved code, tests and documentation satisfy the task |
| Integration validated | Recorded representative integration behavior |
| Methodologically verified | Independent support for the measurement or assessment semantics |
| Operationally qualified | Verified controls for a specified environment and authority level |

## Engineering principles (full list)

See [`../context/product.md`](../context/product.md#engineering-principles)
for the 15 numbered principles this project runs on — they are the
authoritative source; this file only adds the *process* that enforces them.
