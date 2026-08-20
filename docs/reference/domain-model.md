# Domain Model Reference

Core entities and the evaluation case object evaluators operate on. For
architectural rationale, see
[`../context/architecture.md`](../context/architecture.md).

## Entities

| Entity | Purpose | Key fields |
|---|---|---|
| **Project** | An AI application registered in the platform (e.g. `enterprise-rag`) | id, name, slug, description |
| **Dataset** | A versioned collection of evaluation cases | id, project_id, name, version, metadata — immutable once used in an official baseline run; changes bump the version |
| **TestCase** | One evaluation scenario | see `EvaluationCase` below; persists `tags` (e.g. `["retrieval", "refund-policy", "easy"]`) |
| **Experiment** | An evaluated configuration | id, project_id, name, configuration (json), git_commit, prompt_version, model |
| **EvaluationRun** | One execution of a dataset against an experiment | id, experiment_id, dataset_id, status, started_at, completed_at, total/successful/failed_cases |
| **EvaluationResult** | One evaluator result for one test case | id, evaluation_run_id, test_case_id, evaluator_name, evaluator_version, metric_name, score, passed, details |
| **Baseline** | The approved reference evaluation run for a project | id, project_id, evaluation_run_id, created_at, created_by — one active baseline per project initially |

## EvaluationRun status

```
pending → running → completed | failed | cancelled
```

## EvaluationCase

The object evaluators actually operate on (built from persisted test cases
plus application execution output):

```python
class EvaluationCase(BaseModel):
    input: str
    expected_output: str | None = None
    actual_output: str | None = None
    expected_context_ids: list[str] = []
    retrieved_context_ids: list[str] = []
    retrieved_contexts: list[str] = []
    expected_tool_calls: list[dict] = []
    actual_tool_calls: list[dict] = []
    structured_output: dict | None = None
    expected_metadata: dict = {}
    metadata: dict = {}
```

## Related

- Evaluator contract: [`evaluator-contract.md`](evaluator-contract.md)
- Glossary: [`glossary.md`](glossary.md)
