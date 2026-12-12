# Current Task

> **Audience:** Implementers and AI agents only.

**Next up: Task 019 — Complete live Enterprise RAG experiment**
Status: externally pending live judge credentials.

Full scope, deliverables, and acceptance criteria:
[`../tasks/019-first-retrieval-experiment.md`](../tasks/019-first-retrieval-experiment.md)

The [experiment status](../tasks/019-first-retrieval-experiment.md#execution-status)
records the configuration mismatch and prerequisites. Keep Task 019 pending
and unpromoted. Do not resume without approved live access.

## Engineering handoff

2026-12-12 · Uncommitted working tree on `main` at `a617092`. Preserve
the pending documentation, source changes and untracked database guard test.
See the [work log](work_log.md) and [final validation](test_evidence.md#final-validation).

**Next recommendation, subject to owner approval:** resolve [B-01](review_notes.md#b-01)
before accepting remediation. This is separate from Task 019. Keep the
[modular monolith](../ARCHITECTURE.md), consumer adapter boundary and
advisory [gate contract](../reference/policies.md). The CLI calls the API.
Only PASS maps to `passed=true`. Neither a passing suite nor a gate decision
authorizes a release.

Before official evidence, address [remaining risks](../TECHNICAL_DEBT.md)
in effective configuration and principal identity, expected measurement
populations, immutable inputs and baseline history. Follow the
[working rules](../standards/ai_agent_rules.md) for scope and task changes.

## How to use this file

Whoever (human or agent) is about to start work should:
1. Confirm this file still names the task they intend to work on.
2. Update `Status` to `in progress` when starting, `done` when the task's
   Definition of Done is fully met.
3. Update this file to point at the next task before starting it.
4. Log a summary entry in [`work_log.md`](work_log.md) when the task
   completes.
