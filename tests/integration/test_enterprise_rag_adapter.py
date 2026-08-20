"""Enterprise RAG HTTP adapter and evaluation-engine integration tests."""

import json

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.evaluation_engine import EvaluationEngine
from src.domain.evaluation_runs import EvaluationRunStatus
from src.domain.evaluators import EvaluationCase, EvaluationResult
from src.domain.test_cases import NewTestCase
from src.infrastructure.application_runners.enterprise_rag import (
    EnterpriseRAGContractError,
    EnterpriseRAGRunner,
)
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
)
from src.infrastructure.persistence.evaluation_result_repository import (
    SqlAlchemyEvaluationResultRepository,
)
from src.infrastructure.persistence.evaluation_run_repository import (
    SqlAlchemyEvaluationRunRepository,
)
from src.infrastructure.persistence.experiment_repository import (
    SqlAlchemyExperimentRepository,
)
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)
from src.infrastructure.persistence.test_case_repository import (
    SqlAlchemyTestCaseRepository,
)


class CapturingEvaluator:
    name = "capture"
    version = "1.0.0"

    def __init__(self) -> None:
        self.case: EvaluationCase | None = None

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        self.case = case
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="capture",
            score=1.0,
            passed=True,
        )


def _enterprise_rag_handler(request: httpx.Request) -> httpx.Response:
    assert request.headers["authorization"] == "Bearer test-token"
    if request.url.path == "/api/v1/chat/completions":
        assert json.loads(request.content) == {
            "question": "What is the refund policy?",
            "stream": False,
            "strategy": "hybrid_rerank",
        }
        return httpx.Response(
            200,
            json={
                "events": [
                    {"event": "status", "data": {"stage": "retrieving"}},
                    {"event": "token", "data": {"text": "Refunds are available."}},
                    {
                        "event": "usage",
                        "data": {
                            "input_tokens": 120,
                            "output_tokens": 30,
                            "cache_read_input_tokens": 20,
                            "cost_usd": "0.0042",
                            "model": "claude-opus-5",
                        },
                    },
                    {
                        "event": "verdict",
                        "data": {"groundedness": "grounded", "citation_coverage": 1.0},
                    },
                    {"event": "done", "data": {"query_id": "query-1"}},
                ]
            },
        )
    if request.url.path == "/api/v1/queries/query-1":
        return httpx.Response(
            200,
            json={
                "id": "query-1",
                "question": "What is the refund policy?",
                "answer_text": "Refunds are available.",
                "groundedness_verdict": "grounded",
                "citation_coverage": 1.0,
                "retrieved_chunk_ids": ["chunk-1", "chunk-2"],
                "citations": [
                    {"chunk_id": "chunk-1", "cited_text": "Refund policy text"},
                    {"chunk_id": "chunk-2", "cited_text": "Exceptions text"},
                ],
            },
        )
    raise AssertionError(f"unexpected Enterprise RAG path: {request.url.path}")


@pytest.mark.asyncio
async def test_engine_builds_populated_case_from_enterprise_rag_adapter(
    integration_session: AsyncSession,
) -> None:
    project = await SqlAlchemyProjectRepository(integration_session).create(
        name="Enterprise RAG", slug="enterprise-rag-adapter", description=None
    )
    dataset = await SqlAlchemyDatasetRepository(integration_session).create(
        project_id=project.id,
        name="Regression",
        version="v1",
        description=None,
        metadata={},
    )
    experiment = await SqlAlchemyExperimentRepository(integration_session).create(
        project_id=project.id,
        name="Reranked",
        configuration={"strategy": "hybrid_rerank"},
        git_commit="abc123",
        prompt_version="v1",
        model="claude-opus-5",
    )
    await SqlAlchemyTestCaseRepository(integration_session).create(
        dataset.id,
        NewTestCase(
            input="What is the refund policy?",
            expected_output="Refunds are available.",
            expected_context_ids=["chunk-1"],
            tags=["policy"],
        ),
    )
    run_repository = SqlAlchemyEvaluationRunRepository(integration_session)
    run = await run_repository.create(
        experiment_id=experiment.id,
        dataset_id=dataset.id,
        metadata={},
    )
    evaluator = CapturingEvaluator()
    runner = EnterpriseRAGRunner(
        base_url="http://enterprise-rag.test",
        bearer_token="test-token",
        strategy="hybrid_rerank",
        transport=httpx.MockTransport(_enterprise_rag_handler),
    )
    engine = EvaluationEngine(
        run_repository=run_repository,
        test_case_repository=SqlAlchemyTestCaseRepository(integration_session),
        result_repository=SqlAlchemyEvaluationResultRepository(integration_session),
        runner=runner,
        evaluators=[evaluator],
    )

    report = await engine.execute(run.id)

    assert report.run.status is EvaluationRunStatus.COMPLETED
    assert evaluator.case is not None
    assert evaluator.case.input == "What is the refund policy?"
    assert evaluator.case.actual_output == "Refunds are available."
    assert evaluator.case.retrieved_context_ids == ["chunk-1", "chunk-2"]
    assert evaluator.case.retrieved_contexts == [
        "Refund policy text",
        "Exceptions text",
    ]
    assert evaluator.case.metadata["provider"] == "anthropic"
    assert evaluator.case.metadata["model"] == "claude-opus-5"
    assert evaluator.case.metadata["input_tokens"] == 120
    assert evaluator.case.metadata["output_tokens"] == 30
    assert evaluator.case.metadata["cached_tokens"] == 20
    assert evaluator.case.metadata["estimated_cost_usd"] == 0.0042
    assert evaluator.case.metadata["groundedness_verdict"] == "grounded"
    assert isinstance(evaluator.case.metadata["total_ms"], float)


@pytest.mark.asyncio
async def test_adapter_rejects_incomplete_enterprise_rag_contract() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"events": [{"event": "done", "data": {"query_id": "q"}}]},
        )

    runner = EnterpriseRAGRunner(
        base_url="http://enterprise-rag.test",
        dev_user="acme-member",
        transport=httpx.MockTransport(handler),
    )
    case = NewTestCase(input="Question")

    with pytest.raises(EnterpriseRAGContractError, match="one usage event"):
        # A persisted TestCase is the runner contract; this construction keeps
        # the malformed-upstream test independent of PostgreSQL.
        from datetime import UTC, datetime

        from src.domain.test_cases import TestCase

        await runner.execute(
            TestCase(1, 1, case.input, None, [], [], {}, datetime.now(UTC))
        )


@pytest.mark.parametrize(
    ("bearer_token", "dev_user"),
    [(None, None), ("token", "user")],
)
def test_adapter_requires_exactly_one_authentication_mode(
    bearer_token: str | None,
    dev_user: str | None,
) -> None:
    with pytest.raises(ValueError, match="exactly one"):
        EnterpriseRAGRunner(
            base_url="http://enterprise-rag.test",
            bearer_token=bearer_token,
            dev_user=dev_user,
        )
