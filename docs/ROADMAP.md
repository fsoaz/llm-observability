# Roadmap

## Where work stands

[Task 019](tasks/019-first-retrieval-experiment.md) remains the
[active task](execution/current_task.md). Its live generation and judge
phase is blocked on credentials and a pinned judge model. The
[historical retrieval report](execution/experiments/019-retrieval-phase.md)
covers only retrieval. The experiment remains unpromoted.

The [original milestones](context/roadmap.md#milestones) record Tasks 001–018
and 020–026 as implemented. Assess integration, methodology and operational
readiness [separately](standards/ai_agent_rules.md#review-and-maturity).

**Remediation acceptance blocked.** Local [validation](execution/test_evidence.md#final-validation)
passed the automated suite. A separate [B-01 check](execution/review_notes.md#b-01)
reproduced a false PASS. Prioritize strict numeric policy validation and
repeat review before accepting the gate changes. See the [handoff](execution/current_task.md#engineering-handoff).

## Agreed direction and proposed sequence

This sequence guides planning. It does not authorize implementation, reassign
the active task or change published task acceptance criteria.

| Priority | Outcome | Evidence for completion |
|---|---|---|
| 1 | Focused evaluation integrity review | Recheck [known gaps](TECHNICAL_DEBT.md) against a representative workflow. Identify the minimum fixes needed before experimentation and promotion. Seek owner approval for task scope. |
| 2 | Reliable deterministic workflow | Independently verified scoring, populations, effective configuration, compatible comparisons and assessment precedence. Include interrupted and incomplete runs. |
| 3 | First live Enterprise RAG comparison | Approved data, identities, providers, model, expenditure and environment. Preserve sanitized measurements, versions, coverage, policy, limitations and decision reasons. |
| 4 | Portfolio demonstration | Reproducible API and CLI walkthrough, readable comparison report and separate controlled tests showing known degradations, PASS, FAIL and INCONCLUSIVE. |

### Research and acceptance boundaries

Compare operational configurations first. The historical dense versus hybrid
comparison changed more than reranking. A causal reranking experiment needs a
controlled retrieval pipeline and a sufficiently large candidate pool. The
[original task](tasks/019-first-retrieval-experiment.md) specifies vector search
with different pool sizes. Reconcile that scope explicitly before claiming
completion. See the [report format](context/product.md#portfolio-demonstration-scenario).

The 14-case corpus can exercise the workflow. Ten cases have positive gold
contexts. Preserve the denominator for each metric and document unsupported
cases. Prioritize representative coverage and treat 100 cases as a curation
goal in future planning. The [recorded MVP criteria](context/roadmap.md#mvp-completion-criteria)
still specify at least 100 cases and a binary gate. Resolve these differences
before declaring that milestone met.

## Later objectives

- Prioritize security measurements for existing applications while agent
  evaluation awaits a real consumer. Calibrate semantic judges against reference
  cases and human assessments.
- Validate portability with a materially different consumer before generalizing
  integrations. Structured extraction or classification are candidates.
- Support replay where retained evidence permits it. Add Push ingestion only
  for a demonstrated need. Defer a dashboard until backend workflows stabilize.
- Require protected policy selection, attribution, authorization and preserved
  evidence before CI enforcement. Introduce delegated approvals and exceptions
  only with an organizational mandate.

## Open decisions

Verify cloud topology and access controls, consumer runtime and principal
evidence, approved provider configuration, data transmission permissions,
budget and deadlines before live work. A second consumer, hosting limits,
release dates and long-term operating costs remain open. Base scaling decisions
on [measured constraints](context/operations.md#execution-and-cost-targets).
