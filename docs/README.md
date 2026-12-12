# Documentation

GitHub-native Markdown docs for the LLM Evaluation Platform. Organized with
[Diátaxis](https://diataxis.fr/) — pick the quadrant that matches your goal.

## Start here

| I want to… | Go to |
|---|---|
| Understand features and business rules | [Product](PRODUCT.md) |
| Trace requests through the code | [Architecture](ARCHITECTURE.md) |
| See priorities and open decisions | [Roadmap](ROADMAP.md) |
| Review implementation risks | [Technical debt](TECHNICAL_DEBT.md) |
| Run the project locally | [`tutorials/getting-started.md`](tutorials/getting-started.md) |
| Look up a term | [`reference/glossary.md`](reference/glossary.md) |
| Know what's being built now | [`execution/current_task.md`](execution/current_task.md) |

## Tutorials

Learning-oriented, sequential walkthroughs.

| Doc | Status |
|---|---|
| [`tutorials/getting-started.md`](tutorials/getting-started.md) | Available |
| [`tutorials/first-evaluation.md`](tutorials/first-evaluation.md) | Available |
| [`tutorials/baseline-and-gate.md`](tutorials/baseline-and-gate.md) | Available |

## How-To Guides

Goal-oriented problem solvers.

| Doc | Status |
|---|---|
| [`how-to/troubleshooting.md`](how-to/troubleshooting.md) | Available |
| [`how-to/add-an-evaluator.md`](how-to/add-an-evaluator.md) | Available |
| [`how-to/integrate-an-application.md`](how-to/integrate-an-application.md) | Available |
| [`how-to/configure-quality-gate.md`](how-to/configure-quality-gate.md) | Available |
| [`how-to/run-from-ci.md`](how-to/run-from-ci.md) | Available |

## Reference

Exact facts — single source of truth.

| Doc | Contents |
|---|---|
| [`reference/glossary.md`](reference/glossary.md) | Domain terms |
| [`reference/metrics.md`](reference/metrics.md) | Metric formulas and inputs |
| [`reference/policies.md`](reference/policies.md) | Regression delta and quality gate formats |
| [`reference/api.md`](reference/api.md) | REST API routes |
| [`reference/domain-model.md`](reference/domain-model.md) | Entities and EvaluationCase |
| [`reference/evaluator-contract.md`](reference/evaluator-contract.md) | Evaluator protocol and categories |
| [`reference/cli.md`](reference/cli.md) | `llmeval` CLI commands and exit codes |

## Explanation

Conceptual docs — why things work this way.

| Doc | Contents |
|---|---|
| [`context/product.md`](context/product.md) | Vision, principles, demo scenario |
| [`context/architecture.md`](context/architecture.md) | Stack, diagrams, integration modes |
| [Evaluation integrity](context/evaluation-integrity.md) | Target evidence, comparison and assessment requirements |
| [Security](context/security.md) | Trust boundaries and data handling |
| [Operations](context/operations.md) | Development, hosting and execution constraints |
| [`context/roadmap.md`](context/roadmap.md) | Recorded milestones and original acceptance criteria |

## For implementers

Internal docs for developers and AI agents building the platform.

| Doc | Contents |
|---|---|
| [`tasks/`](tasks/) | 26 implementation task specs |
| [`execution/current_task.md`](execution/current_task.md) | Active task pointer |
| [`execution/work_log.md`](execution/work_log.md) | Session log |
| [`standards/ai_agent_rules.md`](standards/ai_agent_rules.md) | Working process and Definition of Done |
| [`standards/testing.md`](standards/testing.md) | Test standards |
| [`standards/documentation.md`](standards/documentation.md) | How to write and maintain docs |

## Writing docs

See [`standards/documentation.md`](standards/documentation.md) for Diátaxis
rules, callout syntax, and the documentation Definition of Done.
