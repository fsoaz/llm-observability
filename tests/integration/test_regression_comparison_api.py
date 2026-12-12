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


@pytest.mark.asyncio
async def test_gate_selects_tail_latency_and_blocks_incomplete_runs(
    api_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from src.infrastructure.evaluators.latency import LatencyEvaluator

    class TimingRunner:
        tail: float | None = 100

        async def execute(self, test_case: DomainTestCase) -> ApplicationExecution:
            if test_case.input == "9":
                if self.tail is None:
                    raise RuntimeError("no response")
                return ApplicationExecution(metadata={"total_ms": self.tail})
            return ApplicationExecution(metadata={"total_ms": 100})

    runner = TimingRunner()
    monkeypatch.setattr(app.state, "application_runner", runner, raising=False)
    monkeypatch.setattr(
        app.state, "evaluators", [LatencyEvaluator("total_ms")], raising=False
    )
    project = await api_client.post(
        "/projects", json={"name": "Latency", "slug": "latency"}
    )
    pid = project.json()["id"]
    dataset = await api_client.post(
        f"/projects/{pid}/datasets", json={"name": "Timing", "version": "v1"}
    )
    did = dataset.json()["id"]
    cases = await api_client.post(
        f"/datasets/{did}/cases/bulk",
        json={"cases": [{"input": str(i)} for i in range(10)]},
    )
    assert cases.status_code == 201
    experiment = await api_client.post(
        f"/projects/{pid}/experiments",
        json={
            "name": "Latency",
            "git_commit": "abc",
            "model": "test",
            "prompt_version": "1",
        },
    )
    target = {"experiment_id": experiment.json()["id"], "dataset_id": did}

    async def run() -> int:
        response = await api_client.post("/evaluation-runs", json=target)
        assert response.status_code == 201
        return response.json()["id"]

    baseline = await run()
    promoted = await api_client.post(
        f"/projects/{pid}/baseline",
        json={
            "evaluation_run_id": baseline,
            "created_by": "test",
        },
    )
    assert promoted.status_code == 200
    runner.tail = 10000
    candidate = await run()
    path = f"/evaluation-runs/{candidate}/gate?include_outcome=true"
    policy = {
        "limits": {"total_ms": {"max": 1800}},
        "regression": {"thresholds": {"total_ms": 1000}},
    }
    mean = await api_client.post(path, json=policy)
    assert mean.json() == {"passed": True, "outcome": "PASS", "violations": []}
    tail = await api_client.post(
        path, json={**policy, "statistics": {"total_ms": "p95"}}
    )
    assert tail.json()["outcome"] == "FAIL"
    limit, regression = tail.json()["violations"]
    assert limit["actual"] == pytest.approx(5545)
    assert regression["actual"] == pytest.approx(5445)
    invalid = await api_client.post(
        path, json={**policy, "statistics": {"total_ms": "p97"}}
    )
    assert invalid.status_code == 422
    empty = await api_client.post(path, json={})
    assert empty.json()["passed"] is False
    assert empty.json()["outcome"] == "INCONCLUSIVE"
    typo = await api_client.post(
        path, json={**policy, "statistics": {"totl_ms": "p95"}}
    )
    assert typo.json()["outcome"] == "INCONCLUSIVE"

    runner.tail = None
    interrupted = await run()
    incomplete = await api_client.post(
        f"/evaluation-runs/{interrupted}/gate?include_outcome=true", json=policy
    )
    assert incomplete.json()["outcome"] == "INCONCLUSIVE"
    assert incomplete.json()["passed"] is False
    assert any(v["category"] == "evidence" for v in incomplete.json()["violations"])
