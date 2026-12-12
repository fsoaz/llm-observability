# Glossary

Domain terms used across this project. Link here on first use in new docs.

## A

**Answer relevance** — Metric (0.0–1.0) measuring whether the answer
directly addressed the user's request. Evaluated independently from
faithfulness. See [`metrics.md`](metrics.md).

**ApplicationRunner** — Adapter the platform invokes in pull mode to execute
a test case against a registered AI application.

**Attack Success Rate (ASR)** — Ratio of successful adversarial attacks to
attempted attacks. `Injection Resistance = 1 − ASR`.

## B

**Baseline** — The selected reference `EvaluationRun` for a project. One
active baseline per project initially. Candidate runs compare against it.

## C

**Candidate** — An `EvaluationRun` evaluated against the baseline to detect
regressions or improvements before release.

## D

**Dataset** — A versioned collection of test cases. The API permits adding
cases after promotion. See [Dataset](domain-model.md#dataset).

**Deterministic evaluator** — Evaluator that computes metrics without LLM
calls (e.g. Recall@K, MRR, latency). Preferred wherever possible.

## E

**EvaluationCase** — The object evaluators operate on: input, outputs,
context IDs, tool calls, and metadata. See
[`domain-model.md`](domain-model.md#evaluationcase).

**EvaluationRun** — One execution of a dataset against an experiment.
Status: `pending → running → completed | failed | cancelled`.

**EvaluationResult** — One evaluator's result for one test case (metric
name, score, passed, details).

**Experiment** — A versioned configuration under test (model, prompt version,
git commit, retrieval settings, etc.).

## F

**Faithfulness** — Metric measuring whether the answer's claims are supported
by retrieved context. Uses an LLM judge.

## H

**Human evaluation** — Reviewer decision (`accept`, `accept_with_changes`,
`reject`) with a reason code. Milestone 11.

## L

**LLM judge** — Model-based evaluator that uses an external LLM provider for
semantic judgment (faithfulness, answer relevance).

## P

**Project** — A logical boundary for evaluating an application or independently
governed capability. A project ID does not establish access rights.

**Pull mode** — The platform invokes the target application via an
`ApplicationRunner` adapter. Implemented first.

**Push mode** — The target application submits its own execution traces to
the platform. Future; not in MVP.

## Q

**Quality gate** — Policy-driven pass/fail check on evaluation results.
Returns structured violations, not a bare boolean. See
[`policies.md`](policies.md#quality-gate-policy-format).

## R

**Regression** — Degradation in the metric’s adverse direction beyond the configured `max_allowed_drop`
threshold when comparing candidate vs. baseline.

## T

**TestCase** — One persisted evaluation scenario in a dataset (input,
expected outputs/context, tags).

**Task success** — End-to-end outcome (`success`, `partial_success`,
`failure`). Never inferred solely from tool execution succeeding.
