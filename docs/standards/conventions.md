# Conventions

Project-wide conventions. Detailed reference material lives under
[`../reference/`](../reference/) — link there instead of duplicating.

## Metrics

Every evaluator returns one or more named metrics with a score and a
`passed` flag — never a single collapsed aggregate (Principle 6).

**Source of truth:** [`../reference/metrics.md`](../reference/metrics.md)

## Judge configuration

Every model-based evaluator result must record judge metadata. See
[`../reference/metrics.md`](../reference/metrics.md#judge-configuration)
and [`../reference/evaluator-contract.md`](../reference/evaluator-contract.md#model-based-evaluators).

## Regression and quality gates

**Source of truth:** [`../reference/policies.md`](../reference/policies.md)

- [Regression delta format](../reference/policies.md#regression-delta-format)
- [Quality gate policy format](../reference/policies.md#quality-gate-policy-format)

## API

**Source of truth:** [`../reference/api.md`](../reference/api.md)

Legacy filename [`api_rules.md`](api_rules.md) redirects here.
