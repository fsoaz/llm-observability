# Technical debt and operational risks

**Open acceptance blocker:** [B-01](execution/review_notes.md#b-01) allows
Boolean regression thresholds to produce a false PASS.

Remaining findings from [baseline](TECHNICAL_BASELINE.md) remediation.
[Local validation](execution/test_evidence.md#baseline-remediation) covers the
dependency updates, direction and statistic checks, incomplete observations,
policy parsing, isolated database tests and migration path. The risks below
are inferred from code. Deployment behavior remains unverified. See the
[roadmap](ROADMAP.md) for planned capabilities.

## Before relying on experiment results

| Verified observation | Risk | Proposed correction and verification |
|---|---|---|
| [Gate](../src/application/quality_gate.py) checks observed metrics against run counters. [Runner exceptions](../src/application/evaluation_engine.py) invalidate the run's aggregates. | An evaluator omitted from both runs and the policy is invisible. Observed application failures and missing observations need distinct semantics. | Bind expected obligations before execution. Test the [decision table](context/evaluation-integrity.md#assess-technical-eligibility) against each case type. |
| [Detector](../src/application/regression_detector.py) uses a fixed set of lower-is-better names. | New cost or timing names default to higher-is-better. | Check direction, unit and statistic when adding metrics. |
| [Run creation](../src/application/evaluation_runs.py) checks ownership. The [shared runner](../src/presentation/api/routers/evaluation_runs.py) gets no experiment configuration. The [adapter](../src/infrastructure/application_runners/enterprise_rag.py) uses configured credentials and strategy, ignoring case-specific principal and date. | Differently labeled experiments may execute identically. Permission or historical results may lack support. | Bind observations to effective configuration and identity. Test mismatched and unknown values against [case requirements](../datasets/enterprise-rag-regression-v1.json). |
| The [default suite](../src/presentation/api/routers/evaluation_runs.py) applies retrieval scoring to every successful execution. [Empty gold sets](reference/metrics.md) give recall 1 and MRR and NDCG 0. The [historical harness](execution/experiments/019-retrieval-phase.md) used ten positive cases. | Aggregates may differ even with identical retrieval. | Define applicable populations before execution. Check positive cases, abstention and adversarial expectations separately. |

## Before official baseline promotion or release assessment

| Verified observation | Risk | Proposed correction and verification |
|---|---|---|
| [Case insertion](../src/application/test_cases.py) remains possible after a run. [Comparison](../src/application/regression_detector.py) uses dataset ID and shared names. The gate also checks case IDs and evaluator versions but lacks immutable definitions. | Different inputs or scoring definitions can appear comparable. | Freeze published content transactionally. Test concurrent publication and case insertion, mismatched definitions and changed populations. |
| [Promotion](../src/application/baselines.py) accepts completed project runs without evidence checks. [Replacement](../src/infrastructure/persistence/baseline_repository.py) overwrites the project reference. [Gate decisions](../src/presentation/api/routers/evaluation_runs.py) are transient. | Incomplete references can be promoted and earlier decisions may be impossible to reconstruct. | Check eligibility, preserve scoped history and bind each assessment to the evidence and policy used. Reconstruct an earlier decision after replacement. |

## Before enabling affected operations

High priority applies to data loss or unauthorized access in the relevant
environment. Verify container settings before integration. Schedule interruption
handling before relying on unattended runs.

| When | Verified observation and risk | Proposed remediation |
|---|---|---|
| Remote access | [FastAPI](../src/presentation/api/main.py) has no caller authentication or project authorization. [Promotion](../src/presentation/api/routers/baselines.py) accepts a supplied actor label. Actual ingress controls are unknown. | Verify [access prerequisites](context/security.md#access-by-environment) before exposure. Test denied operations across all resource access paths. |
| Containerized integration | [Compose](../docker-compose.yml) omits integration settings. [Health](../src/presentation/api/routers/health.py) returns a constant response. A healthy process can lack a runner or schema. | Verify injected settings without printing secrets and check database readiness separately. |
| Long runs and retries | The [CLI](../src/presentation/cli.py) waits for synchronous execution. [Results](../src/infrastructure/persistence/evaluation_result_repository.py) commit individually. The [engine](../src/application/evaluation_engine.py) reuses the session after errors. A failed transaction can prevent recording failure, and retrying a timed-out submission may duplicate work. | Test interruption and transaction failure. Preserve committed evidence, detect unfinished runs and define duplicate submission semantics before retrying. |
