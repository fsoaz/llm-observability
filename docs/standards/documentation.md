# Documentation Standards

> **Audience:** Implementers and AI agents only.

Rules for writing and maintaining documentation on this project. Follow
[Diátaxis](https://diataxis.fr/) — four quadrants, four purposes.

## Diátaxis layout

| Quadrant | Purpose | Location | Write when |
|---|---|---|---|
| **Tutorials** | Learning-oriented; hand-holding | [`docs/tutorials/`](../tutorials/) | A new end-to-end workflow ships |
| **How-To** | Goal-oriented; solve one problem | [`docs/how-to/`](../how-to/) | A non-obvious task needs steps |
| **Reference** | Information-oriented; exact facts | [`docs/reference/`](../reference/) | Behavior, APIs, or schemas are defined |
| **Explanation** | Understanding-oriented; why | [`docs/context/`](../context/) | Architecture or product rationale changes |

**Internal docs** (task specs, execution logs, agent rules) live under
[`docs/tasks/`](../tasks/), [`docs/execution/`](../execution/), and
[`docs/standards/`](../standards/). Label them
`> **Audience:** Implementers and AI agents only.` They are not
user-facing tutorials.

## Single source of truth

Each topic has one authoritative file. Other docs **link**, never copy.

| Topic | Authoritative file |
|---|---|
| Metric formulas | [`reference/metrics.md`](../reference/metrics.md) |
| API routes | [`reference/api.md`](../reference/api.md) (+ FastAPI `/openapi.json` when running) |
| Domain entities | [`reference/domain-model.md`](../reference/domain-model.md) |
| Evaluator contract | [`reference/evaluator-contract.md`](../reference/evaluator-contract.md) |
| Gate/regression policies | [`reference/policies.md`](../reference/policies.md) |
| Intended evidence and decision guarantees | [Evaluation integrity](../context/evaluation-integrity.md) |
| Operating prerequisites and data handling | [Security](../context/security.md) |
| Runtime and deployment constraints | [Operations](../context/operations.md) |
| Product scope and features | [Product](../PRODUCT.md) |
| Current component boundaries and execution | [Architecture](../ARCHITECTURE.md) |
| Planned outcomes and open decisions | [Roadmap](../ROADMAP.md) |
| Verified implementation gaps and proposed fixes | [Technical debt](../TECHNICAL_DEBT.md) |
| Engineering principles | [`context/product.md`](../context/product.md) |
| Task scope | [`tasks/NNN-*.md`](../tasks/) |
| Active work | [`execution/current_task.md`](../execution/current_task.md) |

When a task spec needs a formula or route, link to the reference doc — do
not duplicate inline.

## Decisions and current behavior

Describe implemented contracts in reference pages. Put agreed target behavior
and known gaps in context. Preserve historical records and link to current
status. A discovery recommendation cannot change an approved task or roadmap.
If sources conflict, verify code and tests and seek clarification where needed.

For consequential architectural choices, use a short Architecture Decision
Record (ADR) under `docs/decisions/` when there is a decision worth preserving.
Record status, context, decision, alternatives, consequences and conditions
for revisiting it. Link to the relevant canonical pages. Keep routine choices
in their existing documentation. Distinguish proposals from accepted decisions.

## Writing rules

- **Clarity over cleverness.** One idea per sentence. Active voice, present tense.
- **Front-load meaning.** Put the important word first.
- **Show, don't just tell.** Include copy-paste runnable commands and code.
- **Define jargon on first use** or link to [`reference/glossary.md`](../reference/glossary.md).

## Code blocks

- Always specify the language for syntax highlighting (` ```bash `, ` ```python `, etc.).
- Commands must be copy-paste runnable, or clearly marked as pseudo-code.
- Expected output follows the command when it helps verification.

## Callouts

Use blockquote callouts for severity levels. Do not overuse them.

```markdown
> **Note:** Supplementary information.

> **Warning:** Something may go wrong if ignored.

> **Danger:** Irreversible or security-sensitive action.
```

## Links

- Use relative paths within the repo (`../reference/metrics.md`).
- Link generously — never assume the reader has read prior pages.

## Verification

If you cannot confirm a claim against the current code or behavior, flag it:

```markdown
[VERIFY] This command assumes Task 001 is complete.
```

Resolve all `[VERIFY]` flags before merging documentation to `main`.

## Definition of Done (documentation)

A task is not complete unless documentation is updated **in the same PR**
when:

- Public API behavior changes
- Developer workflow changes (install, run, test, migrate)
- New evaluators, metrics, or policy formats are introduced
- CLI commands or exit codes change

See also the full Definition of Done in
[`ai_agent_rules.md`](ai_agent_rules.md#definition-of-done).

## Maintenance checkpoints

| Milestone | Required doc updates |
|---|---|
| 0 (Task 001) | README Getting Started, `tutorials/getting-started.md`, `how-to/troubleshooting.md` |
| 3 (Task 015) | `reference/api.md` examples, `tutorials/first-evaluation.md` |
| 7 (Tasks 023–025) | `reference/policies.md`, `tutorials/baseline-and-gate.md`, `how-to/configure-quality-gate.md` |
| 8 (Task 026) | `reference/cli.md`, `how-to/run-from-ci.md` |

Before each milestone merge, verify linked commands still run and examples
match test fixtures.

## Changelog

Maintain [`CHANGELOG.md`](../../CHANGELOG.md) at the repo root for
human-readable release notes. Commit messages are not a changelog.
