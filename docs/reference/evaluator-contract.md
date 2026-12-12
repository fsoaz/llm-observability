# Evaluator Contract Reference

Evaluators never know which application generated the response — they
operate only on the `EvaluationCase` and their own configuration. This
keeps the platform model- and application-agnostic.

## Protocol

```python
from typing import Protocol

class Evaluator(Protocol):
    name: str
    version: str

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult: ...
```

Implemented in Task 007. No dynamic plugin registry is used; concrete
evaluators are passed explicitly as a list to `create_app` (or assembled by
`get_evaluator_suite` in `src/presentation/api/routers/evaluation_runs.py`).

`EvaluationResult` contains evaluator name/version, metric name, score, passed
flag, details, and creation time. Persistence identifiers are optional while an
evaluator computes a result and required by the `evaluation_results` table when
the result is stored. Scores are not globally constrained to 0–1 because
latency and cost evaluators produce metrics in their natural units.

Task 014 adds `EvaluationResultRepository.create` and `list_by_run`. The engine
binds the run and test-case identifiers after evaluation and before persistence.
If an evaluator raises, the engine persists a failed `{evaluator_name}_error`
result with score `0`, `passed=false`, and a sanitized exception type, then
continues with the remaining evaluator suite.

See [`domain-model.md`](domain-model.md#evaluationcase) for the
`EvaluationCase` shape.

## Evaluator categories

### Deterministic

Prefer deterministic measurements where sufficient. The implementations
below return one metric per invocation. The engine runs the configured list
for every successful application execution. It has no explicit applicability
status. A per-case `passed` flag describes the evaluator's criterion.

`RetrievalRecallEvaluator` is implemented with name `retrieval_recall` and
version `1.0.0`. It supports K values 1, 3, 5, and 10, emits
`recall_at_{k}`, and passes only at complete recall (`score == 1.0`). It uses
unique expected/retrieved IDs and only the first K retrieved positions.

`MRREvaluator` is implemented with name `mrr` and version `1.0.0`. It emits
`mrr`, records the first relevant rank in details, and passes when at least one
relevant document was retrieved (`score > 0`).

`NDCGEvaluator` is implemented with name `ndcg` and version `1.0.0`. It emits
`ndcg_at_{k}` for K values 1, 3, 5, and 10, uses binary relevance with
logarithmic rank discount, and passes only for a perfect normalized ranking.
Duplicate retrieved document IDs receive gain only at their first occurrence.

`StructuredOutputEvaluator` is implemented with name `structured_output` and
version `1.0.0`. It accepts a Pydantic model class, validates the parsed
`structured_output` when present, and otherwise parses `actual_output` as JSON.
Validation is strict: coercible wrong types still fail. It emits the binary
`structured_output_validity` metric and returns a primary status plus all
normalized errors. Status values are `valid`, `invalid`, `missing_field`,
`wrong_type`, `invalid_enum`, and `parser_error`; error details never include
the rejected input value.

`LatencyEvaluator` is implemented with name `latency` and version `1.0.0`.
Each instance selects one application-supplied metadata field: `total_ms`,
`retrieval_ms`, `reranking_ms`, `generation_ms`, `tool_ms`, or
`validation_ms`. It emits that field as a natural-unit millisecond score and
rejects missing, Boolean, non-numeric, negative, or non-finite values. Latency
has no intrinsic per-case pass threshold, so valid measurements pass; policy
limits are evaluated later by quality gates.

`CostEvaluator` is implemented with name `cost` and version `1.0.0`. It reads
provider, model, input/output/cached token counts, and an optional reported cost
from case metadata. Configured provider/model rates are injected through a
`PricingTable`; the evaluator contains no hardcoded provider prices. Cached
tokens are a subset of input tokens and are charged at their cached-input rate,
while remaining input and output tokens use their own per-million-token rates.
It emits `estimated_cost_usd`; any application-reported estimate is retained in
details for comparison but does not override reproducible configured pricing.

### Model-based

The two implemented judge evaluators are faithfulness and answer relevance.

Every model-based evaluator must record:

- `judge_provider`
- `judge_model`
- `judge_prompt_version`
- `judge_temperature`
- `judge_schema_version`

Judge configuration is never hidden (Principle 12).

Model-based evaluators depend on the provider-agnostic
`LLMJudgeProvider.evaluate(JudgeRequest) -> JudgeResponse` protocol. A request
contains instructions, evaluator input, a stable schema name, and a strict JSON
output schema. A response contains the parsed JSON object plus provider, actual
model, provider request ID, and input/output/cached token counts.

The OpenAI adapter uses `POST /v1/responses` with strict JSON Schema output. It
requires `OPENAI_API_KEY` and `OPENAI_JUDGE_MODEL`; the optional
`OPENAI_BASE_URL` and `OPENAI_TIMEOUT_SECONDS` settings support compatible
endpoints and runtime tuning. Invalid or ambiguous response content fails
closed with `OpenAIJudgeContractError`. Evaluators import only the protocol and
domain values, so changing providers affects dependency wiring rather than
evaluator logic.

`FaithfulnessEvaluator` is implemented with name `faithfulness` and version
`1.0.0`. It sends the question, actual answer, and indexed retrieved contexts
to an injected `LLMJudgeProvider` at temperature 0. The strict response contains
only claim text, a support Boolean, and zero-based evidence-context indices; it
has no free-form reasoning field. The evaluator emits `faithfulness` as
supported claims divided by total claims, with a vacuous score of 1.0 when the
judge finds no factual claims. The default pass threshold is 1.0 and may be
configured between 0 and 1. Unknown evidence indices and evidence attached to
unsupported claims fail closed.

`AnswerRelevanceEvaluator` is implemented with name `answer_relevance` and
version `1.0.0`. It sends only the user request and actual answer to the injected
judge at temperature 0; retrieved contexts are deliberately excluded so the
metric remains independent from faithfulness. Its strict response contains a
normalized score and one concise reason code: `direct`, `partial`, `evasive`,
`off_topic`, or `no_answer`. The default pass threshold is 0.8 and may be
configured between 0 and 1. Every result records the same judge provenance,
prompt/schema versions, temperature, and usage fields as Faithfulness.

### Human

Future (Milestone 11). Decision values:

- `accept`
- `accept_with_changes`
- `reject`

Reason codes: `incorrect`, `hallucination`, `incomplete`, `irrelevant`,
`wrong_tool`, `security_issue`, `bad_format`, `other`.

## Related

- Metric formulas: [`metrics.md`](metrics.md)
- Evaluation engine responsibilities:
  [`../context/architecture.md`](../context/architecture.md#evaluation-engine)
