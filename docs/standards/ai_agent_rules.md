# AI Agent Working Rules

> **Audience:** Implementers and AI agents only.

These rules govern how any agent (or human) implements tasks on this
project. They exist to keep a rapidly-evolving evaluation codebase simple
and reviewable, per [`../context/product.md`](../context/product.md#engineering-principles)
principles 1, 8, 9, and 10 in particular.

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

## Engineering Squad

### Activate in a new session

Use an authorized checkout of the private Engineering Squad repository. The
commands assume a sibling checkout named `engineering-squad`. Set
`ENGINEERING_SQUAD_DIR` to its absolute path if it lives elsewhere. If you need
a checkout, get the approved GitHub repository from the maintainer and clone it
with your existing GitHub access. Keep the checkout and Skill files separate
from this project.

This project pins Engineering Squad `v1.0.2`, which uses handoff protocol
`2.0`. Contract paths can contain literal square brackets. The validators
reject duplicate JSON fields in handoffs and execution reports. See the
[private release record](https://github.com/fsoaz/engineering-squad/releases/tag/v1.0.2).

From this project's root, verify the `v1.0.2` tag against the pinned commit
and explicitly read the framework instructions and entry-point skills.

```bash
squad_dir=${ENGINEERING_SQUAD_DIR:-../engineering-squad}
squad_rev=1e321a422023baa00ba3239f1211d00b9a3f8b0a3c1383359cca7e3871fb5cd0
squad_tag=$(git -C "$squad_dir" rev-parse --verify 'refs/tags/v1.0.2^{commit}') &&
  test "$squad_tag" = "$squad_rev" &&
  git -C "$squad_dir" show \
    "$squad_rev:AGENTS.md" \
    "$squad_rev:core/orchestration.md" \
    "$squad_rev:core/quality-gates.md" \
    "$squad_rev:skills/planning-orchestrator/SKILL.md" \
    "$squad_rev:skills/execution-orchestrator/SKILL.md"
```

Use the planning skill to classify the task before editing. Load role-specific
skills and their references from the same commit as needed. Run any required
framework validators from a clean checkout detached at that commit. If you use
local Skill archives, regenerate the complete packages at that commit so the
instructions, schemas, and validators match. If activation fails, record the
reason and follow the repository's [AGENTS.md](../../AGENTS.md) and
[Definition of Done](#definition-of-done) for work that can proceed without
Engineering Squad.

### Choose a mode and record the work

- **Fast** applies to clearly scoped, routine, reversible work after checking
  for Critical triggers. Keep one record in the [work log](../execution/work_log.md)
  with the task's authorization, starting revisions, allowed paths, acceptance
  criteria, check results, and reviewed candidate.
- **Standard** applies when the work needs a pinned specification, formal v2
  handoff, execution report, and review. Use a separate review context when
  available, and record how the review was performed.
- **Critical** applies to authentication or access changes, sensitive data,
  destructive migrations, permission changes, irreversible effects, or unresolved
  material risk. Use the formal records, obtain explicit human planning approval
  before execution, and require independent security review and human delivery
  approval. Merge and deployment each require separate authorization.

For formal work, follow `protocols/engineering-handoff.md` at the pinned
revision and link the handoff, execution report, and review from the project's
execution records. Validate the original handoff at intake and the handoff and
report together before review. Use the framework revision recorded for each
archived pair. Record checks against the actual candidate and disclose any
unverified prerequisites.

### Engineering Squad v1.0.0 pilot

The [Fast pilot entry](../execution/work_log.md#2026-12-19--engineering-squad-fast-pilot)
records the first use of the workflow in this project.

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

A task is not complete unless:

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

## Engineering principles (full list)

See [`../context/product.md`](../context/product.md#engineering-principles)
for the 15 numbered principles this project runs on — they are the
authoritative source; this file only adds the *process* that enforces them.
