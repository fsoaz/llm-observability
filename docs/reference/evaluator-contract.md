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

See [`domain-model.md`](domain-model.md#evaluationcase) for the
`EvaluationCase` shape.

## Evaluator categories

### Deterministic

Preferred wherever possible (Principle 7):

RetrievalRecall, PrecisionAtK, MRR, NDCG, JsonSchema, ToolName,
ToolArgument, Latency, Cost.

### Model-based

LLM judge required: Faithfulness, AnswerRelevance, SemanticCorrectness.

Every model-based evaluator must record:

- `judge_provider`
- `judge_model`
- `judge_prompt_version`
- `judge_temperature`
- `judge_schema_version`

Judge configuration is never hidden (Principle 12).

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
