"""Full create, execute, and fetch-results API flow."""

from enum import StrEnum

import pytest
from httpx import AsyncClient
from pydantic import BaseModel

from src.application.evaluation_engine import ApplicationExecution
from src.domain.test_cases import TestCase as DomainTestCase
from src.infrastructure.evaluators.cost import (
    CostEvaluator,
    MappingPricingTable,
    ModelPricing,
)
from src.infrastructure.evaluators.latency import LatencyEvaluator
from src.infrastructure.evaluators.mrr import MRREvaluator
from src.infrastructure.evaluators.ndcg import NDCGEvaluator
from src.infrastructure.evaluators.retrieval_recall import RetrievalRecallEvaluator
from src.infrastructure.evaluators.structured_output import StructuredOutputEvaluator
from src.presentation.api.main import app


class AnswerKind(StrEnum):
    ANSWER = "answer"
    REFUSAL = "refusal"


class AnswerSchema(BaseModel):
    answer: str
    kind: AnswerKind


class ApiRunner:
    async def execute(self, test_case: DomainTestCase) -> ApplicationExecution:
        return ApplicationExecution(
            actual_output='{"answer":"Grounded","kind":"answer"}',
            retrieved_context_ids=["other", "expected"],
            retrieved_contexts=["Other context", "Expected context"],
            structured_output={"answer": "Grounded", "kind": "answer"},
            metadata={
                "total_ms": 25.0,
                "provider": "example",
                "model": "model-1",
                "input_tokens": 1_000,
                "output_tokens": 500,
                "cached_tokens": 100,
            },
        )


def _evaluator_suite() -> list[object]:
    pricing = MappingPricingTable(
        {
            ("example", "model-1"): ModelPricing(
                input_per_million_usd=1.0,
                output_per_million_usd=2.0,
                cached_input_per_million_usd=0.5,
            )
        }
    )
    return [
        RetrievalRecallEvaluator(5),
        MRREvaluator(),
        NDCGEvaluator(5),
        StructuredOutputEvaluator(AnswerSchema),
        LatencyEvaluator("total_ms"),
        CostEvaluator(pricing),
    ]


@pytest.mark.asyncio
async def test_full_evaluation_flow_through_api(api_client: AsyncClient) -> None:
    app.state.application_runner = ApiRunner()
    app.state.evaluators = _evaluator_suite()
    try:
        project_response = await api_client.post(
            "/projects",
            json={"name": "API App", "slug": "evaluation-api"},
        )
        assert project_response.status_code == 201
        project_id = project_response.json()["id"]

        dataset_response = await api_client.post(
            f"/projects/{project_id}/datasets",
            json={"name": "Regression", "version": "v1"},
        )
        assert dataset_response.status_code == 201
        dataset_id = dataset_response.json()["id"]

        cases_response = await api_client.post(
            f"/datasets/{dataset_id}/cases/bulk",
            json={
                "cases": [
                    {
                        "input": "Question",
                        "expected_output": "Grounded",
                        "expected_context_ids": ["expected"],
                        "tags": ["api"],
                    }
                ]
            },
        )
        assert cases_response.status_code == 201
        case_id = cases_response.json()[0]["id"]

        experiment_response = await api_client.post(
            f"/projects/{project_id}/experiments",
            json={
                "name": "Baseline",
                "configuration": {},
                "git_commit": "abc123",
                "prompt_version": "v1",
                "model": "model-1",
            },
        )
        assert experiment_response.status_code == 201
        experiment_id = experiment_response.json()["id"]

        create_response = await api_client.post(
            "/evaluation-runs",
            json={
                "experiment_id": experiment_id,
                "dataset_id": dataset_id,
                "metadata": {"trigger": "integration-test"},
            },
        )
        assert create_response.status_code == 201
        created = create_response.json()
        run_id = created["id"]
        assert created["status"] == "completed"
        assert created["total_cases"] == 1
        assert created["successful_cases"] == 1
        assert created["failed_cases"] == 0
        assert created["metadata"] == {"trigger": "integration-test"}

        get_response = await api_client.get(f"/evaluation-runs/{run_id}")
        assert get_response.status_code == 200
        assert get_response.json() == created

        results_response = await api_client.get(
            f"/evaluation-runs/{run_id}/results"
        )
        assert results_response.status_code == 200
        results = results_response.json()
        assert [result["metric_name"] for result in results] == [
            "recall_at_5",
            "mrr",
            "ndcg_at_5",
            "structured_output_validity",
            "total_ms",
            "estimated_cost_usd",
        ]
        assert all(result["evaluation_run_id"] == run_id for result in results)
        assert all(result["test_case_id"] == case_id for result in results)
        by_metric = {result["metric_name"]: result for result in results}
        assert by_metric["mrr"]["score"] == 0.5
        assert by_metric["ndcg_at_5"]["passed"] is False
        assert all(
            result["passed"] is True
            for result in results
            if result["metric_name"] != "ndcg_at_5"
        )

        summary_response = await api_client.get(
            f"/evaluation-runs/{run_id}/summary"
        )
        assert summary_response.status_code == 200
        summary = summary_response.json()
        assert [item["metric_name"] for item in summary] == [
            result["metric_name"] for result in results
        ]
        assert all(item["count"] == 1 for item in summary)
        summary_by_metric = {item["metric_name"]: item for item in summary}
        assert summary_by_metric["mrr"]["mean"] == 0.5
        assert summary_by_metric["mrr"]["success_rate"] == 1.0
        assert summary_by_metric["ndcg_at_5"]["success_rate"] == 0.0
    finally:
        del app.state.application_runner
        del app.state.evaluators


@pytest.mark.asyncio
async def test_create_run_requires_configured_execution_dependencies(
    api_client: AsyncClient,
) -> None:
    response = await api_client.post(
        "/evaluation-runs",
        json={"experiment_id": 1, "dataset_id": 1},
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Application runner is not configured"}


@pytest.mark.asyncio
async def test_run_and_results_return_not_found(api_client: AsyncClient) -> None:
    run_response = await api_client.get("/evaluation-runs/999")
    results_response = await api_client.get("/evaluation-runs/999/results")
    summary_response = await api_client.get("/evaluation-runs/999/summary")

    assert run_response.status_code == 404
    assert results_response.status_code == 404
    assert summary_response.status_code == 404
