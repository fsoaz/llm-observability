# Evaluation integrity

These are the agreed requirements for trustworthy evaluation. They guide
future work. The [domain model](../reference/domain-model.md), [metrics](../reference/metrics.md)
and [gate reference](../reference/policies.md) describe today's behavior.

## Define the experiment before execution

- A project groups an application or capability with its own evaluation
  lifecycle. A separate dataset or suite alone does not require a new project.
- A dataset moves from editable **draft** to **published** to **archived**.
  Publication must bind a verifiable identity to the exact evaluation content
  and transactionally prevent further edits, including concurrent case additions.
  Changes require a new version. Preserve archived versions for historical use
  subject to retention rules. Draft results are exploratory unless the evaluated
  content was preserved under equivalent immutable guarantees.
- Bind each run to immutable dataset, experiment and evaluation suite definitions.
  Prefer reviewable Git definitions where useful. Allow other authoring sources
  through explicit import and content verification. The preserved definition
  used at execution takes precedence over subsequent source edits.
- A suite defines what to measure and how. Its identity covers evaluator versions,
  parameters, judge model, prompt and schema, applicability, measurement
  obligations, scoring rules, units, ranges, direction and aggregation. Include
  thresholds that change the measurement itself. A policy specifies acceptance
  limits, mandatory comparisons and degradation tolerances on those measurements.
- Record the application build, model, prompt, parameters and material execution
  conditions alongside the execution they describe. Distinguish declared,
  requested, reported, independently verified and unknown values. Material
  mismatches invalidate affected official comparisons. An unverified declaration
  cannot satisfy a requirement for verified identity.

## Account for every obligation

Establish mandatory cases and evaluator obligations before execution. Use case
expectations, suite rules and evaluator prerequisites to determine applicability.
Keep applicability separate from whether a measurement could actually be made.
Initially require **100% accounting** for mandatory cases and applicable obligations.

An observed wrong answer, refusal or application failure can be valid negative
evidence under the case contract. A judge failure or lost response can leave
evidence missing. Record the observation and its limits without guessing the cause.
Never exclude a case just because the application failed or the score was poor.

Report expected and applicable populations, valid observations, missing or invalid
evidence, exclusions with reasons, and coverage. Aggregate only valid applicable
measurements. For example, if 90 of 100 requests return answers and ten fail,
report the ten failures alongside any mean computed over 90 answers. A high
faithfulness score alone cannot establish that the application answered correctly,
abstained appropriately or respected access restrictions.

## Compare compatible evidence

Exploratory comparisons may expose incompatibilities. Official comparisons
require matching immutable content and case populations, compatible execution
conditions and initially exact matches of relevant measurement definitions.
Check each metric independently. Allow intended application variables to differ.
An observed difference alone cannot establish its cause.

Select baselines automatically by project, immutable dataset version and suite
content identity. Preserve promotions and their history. Promotion requires
complete valid evidence and applicable acceptance criteria. Establish the first
baseline using absolute criteria. A baseline confers no release authorization.

An explicit cross-suite comparison may use matching measurement definitions
without promoting the baseline into another scope. A new metric can use an
absolute limit without a baseline unless policy requires a regression comparison.

## Assess technical eligibility

Reject invalid or non-finite measurements. Use the selected statistic in its
defined units, inclusive minimums and maximums, and metric-specific absolute
degradation tolerances. A decrease in recall and an increase in latency are
both degradations. Defer relative thresholds until zero denominators and numerical
boundaries are defined. Mandatory security failures block approval independently.

Apply the first matching rule and retain all violations and evidence deficiencies.

| Condition | Target outcome | Eligible |
|---|---|---|
| Valid evidence establishes any mandatory violation, even if other evidence is missing | FAIL | No |
| No established violation, but mandatory evidence is missing, invalid or incompatible, or the mandatory population or policy is empty | INCONCLUSIVE | No |
| All mandatory criteria are satisfied with sufficient valid evidence | PASS | Yes |

Only PASS maps to a true compatibility Boolean. The [current gate](../reference/policies.md)
exposes all three outcomes on request. It checks observed populations but
lacks an immutable record of all intended obligations.
Keep policy assessment deterministic. A new policy creates a new assessment
of compatible evidence. An [authorized exception](security.md#release-authority)
leaves the original assessment intact.

## Preserve what supports the conclusion

Keep a sanitized record of artifact identities, execution conditions, attempts,
observations, coverage, aggregation semantics, baseline and policy definitions,
outcomes, reasons and limitations. Preserve original provenance limits, including
for legacy data. Distinguish three different guarantees.

| Capability | Evidence needed |
|---|---|
| Reconstruct a decision | Retained measurements, definitions, comparisons and policy |
| Recompute a metric | Evaluator inputs and the exact measurement definition |
| Re-execute an experiment | Identified application, dataset, configuration and environment |

A single documented execution can validate a workflow. For stronger comparative
claims, investigate variability with repetitions and, where appropriate, paired
comparisons and uncertainty estimates. Separate observed differences, practical
significance, statistical uncertainty and policy acceptance. External models
may produce different outputs on repetition.
