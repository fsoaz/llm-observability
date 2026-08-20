# Add an Evaluator

Implement and register a new pluggable evaluator.

## Prerequisites

- Familiarity with [`../reference/evaluator-contract.md`](../reference/evaluator-contract.md)
- A metric definition with explicit inputs, score semantics, and pass criteria

## Implement the contract

Create the evaluator under `src/infrastructure/evaluators/`. It must expose a
stable `name` and `version` and implement the asynchronous domain contract:

```python
from src.domain.evaluators import EvaluationCase, EvaluationResult


class ExactMatchEvaluator:
    name = "exact_match"
    version = "1.0.0"

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        matched = case.actual_output == case.expected_output
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="exact_match",
            score=float(matched),
            passed=matched,
            details={},
        )
```

Keep evaluator logic independent of HTTP, persistence, and application-specific
payloads. Use only normalized `EvaluationCase` fields and return one named
`EvaluationResult` per invocation.

## Register the evaluator

Pass the evaluator in the suite used to construct the application:

```python
app = create_app(
    application_runner=runner,
    evaluators=[ExactMatchEvaluator()],
)
```

For the default Enterprise RAG runtime, add it to the suite assembled by
`get_evaluator_suite` in
`src/presentation/api/routers/evaluation_runs.py`. Registration order controls
execution order but does not combine metric results.

## Test it

Add focused tests under `tests/evaluators/` covering normal, boundary, missing,
and malformed inputs. Also assert that the class satisfies the protocol:

```python
from src.domain.evaluators import Evaluator

evaluator: Evaluator = ExactMatchEvaluator()
```

Run:

```bash
uv run pytest tests/evaluators
uv run ruff check .
uv run mypy src
```

## Related

- Task spec: [`../tasks/007-evaluator-abstraction.md`](../tasks/007-evaluator-abstraction.md)
- Metric formulas: [`../reference/metrics.md`](../reference/metrics.md)
