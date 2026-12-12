# Integrate an Application

Connect an AI application to the platform via pull-mode integration.

The `ApplicationRunner` port, API configuration seam, and Enterprise RAG HTTP
adapter are implemented.

## Prerequisites

- A registered project in the platform
- An application that can execute test cases and return execution traces

Configure the FastAPI application with a runner and evaluator suite:

```python
app = create_app(
    application_runner=my_runner,
    evaluators=[RetrievalRecallEvaluator(5), MRREvaluator()],
)
```

The runner implements `async execute(test_case) -> ApplicationExecution` and
returns only application output/traces. It does not contain evaluation logic.
Run creation returns `503` when either dependency is absent, avoiding empty or
misleading official runs.

## Configure Enterprise RAG

The adapter uses Enterprise RAG's actual non-streaming chat and query endpoints:

```text
POST /api/v1/chat/completions
GET  /api/v1/queries/{query_id}
```

Configure the API process itself. The [Compose service](../context/operations.md#configuration-and-persistence)
does not forward these settings. Use an approved destination and protected
transport for bearer credentials. The following values illustrate the settings.

```env
ENTERPRISE_RAG_BASE_URL=https://enterprise-rag.example.com
ENTERPRISE_RAG_BEARER_TOKEN=<runtime-secret>
ENTERPRISE_RAG_STRATEGY=hybrid_rrf
ENTERPRISE_RAG_TIMEOUT_SECONDS=60
ENTERPRISE_RAG_PROVIDER=anthropic
```

For local development only, when Enterprise RAG itself has
`DEV_AUTH_BYPASS=true`, replace the token with:

```env
ENTERPRISE_RAG_DEV_USER=acme-member
```

Never configure both authentication modes. The dev-user header is trusted by
the upstream application without verification and must not be used outside a
local machine.

The adapter uses one configured principal and strategy across cases. It
does not apply `acting_user` or `as_of` from case metadata. Registration of an
experiment alone does not switch strategies. Verify effective configuration
and [principal evidence](../context/security.md#integrations-and-data) before
drawing conclusions from permission or historical cases.

With these settings, the evaluation API lazily installs the adapter and a
default retrieval suite. For custom schemas, cost pricing, cutoffs, or latency
dimensions, construct `EnterpriseRAGRunner.from_settings(settings)` and pass an
explicit evaluator suite to `create_app`.

The adapter sends the test case input as `question`, sets `stream=false`, and
selects the configured strategy. It concatenates no business logic: the
upstream persisted query remains authoritative. Retrieved context bodies are
limited to citation text exposed by Enterprise RAG; every retrieved chunk ID is
still retained for Recall/MRR/NDCG.

## Import the regression dataset

The versioned
[`enterprise-rag-regression-v1.json`](../../datasets/enterprise-rag-regression-v1.json)
manifest mirrors every golden case currently checked into Enterprise RAG. It
contains 14 curated cases across all six roadmap categories. This is
intentionally below the 100-case target: the source application currently has
14 genuine cases, and synthetic filler would make the baseline misleading.

Validate the manifest before import:

```bash
uv run pytest tests/datasets/test_enterprise_rag_regression_v1.py -q
```

Create a dataset named `enterprise-rag-regression` at version `v1`, retain the
manifest's `source` object in the dataset metadata, and note the returned
dataset ID. Import all cases through the existing transactional endpoint:

```bash
export LLMEVAL_API_URL=http://localhost:8000
export LLMEVAL_DATASET_ID=1  # Replace 1 with your dataset ID
jq '{cases: .cases}' datasets/enterprise-rag-regression-v1.json \
  | curl --fail-with-body \
      -H 'Content-Type: application/json' \
      --data-binary @- \
      "$LLMEVAL_API_URL/datasets/$LLMEVAL_DATASET_ID/cases/bulk"
```

Treat the checked-in v1 manifest as immutable after its first baseline run.
Curate additional real cases in a new version rather than changing baseline
inputs in place.

## Related

- Integration modes: [`../context/architecture.md`](../context/architecture.md#application-integration-modes)
- Task spec: [`../tasks/017-enterprise-rag-adapter.md`](../tasks/017-enterprise-rag-adapter.md)
- Dataset task: [`../tasks/018-enterprise-rag-regression-dataset.md`](../tasks/018-enterprise-rag-regression-dataset.md)
