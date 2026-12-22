"""Persisted baseline/candidate comparison API tests."""

import pytest
from httpx import AsyncClient

from src.application.evaluation_engine import ApplicationExecution
from src.domain.test_cases import TestCase as DomainTestCase
from src.infrastructure.evaluators.mrr import MRREvaluator
from src.presentation.api.main import app


class MutableRetrievalRunner:
    def __init__(self) -> None:
        self.retrieved_ids = ["expected"]

    async def execute(self, test_case: DomainTestCase) -> ApplicationExecution:
        return ApplicationExecution(retrieved_context_ids=self.retrieved_ids)


@pytest.mark.asyncio
async def test_api_compares_candidate_with_active_baseline_at_exact_boundary(
    api_client: AsyncClient,
) -> None:
    runner = MutableRetrievalRunner()
    app.state.application_runner = runner
    app.state.evaluators = [MRREvaluator()]
    try:
        project = await api_client.post(
            "/projects",
            json={"name": "Comparison", "slug": "comparison-api"},
        )
        project_id = project.json()["id"]
        dataset = await api_client.post(
            f"/projects/{project_id}/datasets",
            json={"name": "Regression", "version": "v1"},
        )
        dataset_id = dataset.json()["id"]
        await api_client.post(
            f"/datasets/{dataset_id}/cases",
            json={
                "input": "Question",
                "expected_context_ids": ["expected"],
            },
        )
        experiment = await api_client.post(
            f"/projects/{project_id}/experiments",
            json={
                "name": "Test configuration",
                "configuration": {"test_only": True},
                "git_commit": "abc123",
                "prompt_version": "v1",
                "model": "test-model",
            },
        )
        experiment_id = experiment.json()["id"]
        baseline_run = await api_client.post(
            "/evaluation-runs",
            json={"experiment_id": experiment_id, "dataset_id": dataset_id},
        )
        baseline_id = baseline_run.json()["id"]
        await api_client.post(
            f"/projects/{project_id}/baseline",
            json={"evaluation_run_id": baseline_id, "created_by": "test-owner"},
        )

        runner.retrieved_ids = ["other", "expected"]
        candidate_run = await api_client.post(
            "/evaluation-runs",
            json={"experiment_id": experiment_id, "dataset_id": dataset_id},
        )
        candidate_id = candidate_run.json()["id"]

        boundary = await api_client.get(
            f"/evaluation-runs/{candidate_id}/compare/{baseline_id}",
            params=[("threshold", "mrr=0.5")],
        )
        regression = await api_client.get(
            f"/evaluation-runs/{candidate_id}/compare/{baseline_id}",
            params=[("threshold", "mrr=0.49")],
        )
        failed_gate = await api_client.post(
            f"/evaluation-runs/{candidate_id}/gate",
            json={
                "required": {"mrr": {"min": 0.75}},
                "regression": {"max_metric_drop": 0.5},
            },
        )
        passed_gate = await api_client.post(
            f"/evaluation-runs/{candidate_id}/gate",
            json={
                "required": {"mrr": {"min": 0.5}},
                "regression": {"max_metric_drop": 0.5},
            },
        )

        assert boundary.status_code == 200
        assert boundary.json() == [
            {
                "metric": "mrr",
                "baseline": 1.0,
                "candidate": 0.5,
                "delta": -0.5,
                "max_allowed_drop": 0.5,
                "regression": False,
            }
        ]
        assert regression.json()[0]["regression"] is True
        assert failed_gate.json() == {
            "passed": False,
            "violations": [
                {
                    "metric": "mrr",
                    "actual": 0.5,
                    "required": ">= 0.75",
                    "category": "required",
                }
            ],
        }
        assert passed_gate.json() == {"passed": True, "violations": []}
    finally:
        del app.state.application_runner
        del app.state.evaluators


@pytest.mark.asyncio
async def test_api_rejects_invalid_threshold_and_missing_runs(
    api_client: AsyncClient,
) -> None:
    invalid = await api_client.get(
        "/evaluation-runs/2/compare/1",
        params=[("threshold", "mrr=not-a-number")],
    )
    missing = await api_client.get("/evaluation-runs/999/compare/998")

    assert invalid.status_code == 422
    assert missing.status_code == 404


async def test_gate_rejects_boolean_security_limit(api_client: AsyncClient) -> None:
    response = await api_client.post(
        "/evaluation-runs/1/gate",
        json={"limits": {"attack_success_rate": {"max": True}}},
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == [
        "body",
        "limits",
        "attack_success_rate",
        "max",
    ]
