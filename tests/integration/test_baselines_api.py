"""Baseline persistence and API integration tests."""

from datetime import UTC, datetime

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.persistence.evaluation_run_repository import (
    SqlAlchemyEvaluationRunRepository,
)


async def _create_targets(
    api_client: AsyncClient,
    integration_session: AsyncSession,
    *,
    suffix: str,
) -> tuple[int, int, int]:
    project_response = await api_client.post(
        "/projects",
        json={"name": f"Project {suffix}", "slug": f"baseline-{suffix}"},
    )
    project_id = project_response.json()["id"]
    dataset_response = await api_client.post(
        f"/projects/{project_id}/datasets",
        json={"name": "Regression", "version": "v1"},
    )
    experiment_response = await api_client.post(
        f"/projects/{project_id}/experiments",
        json={
            "name": "Baseline",
            "configuration": {},
            "git_commit": "abc123",
            "prompt_version": "v1",
            "model": "test-model",
        },
    )
    repository = SqlAlchemyEvaluationRunRepository(integration_session)
    run = await repository.create(
        experiment_id=experiment_response.json()["id"],
        dataset_id=dataset_response.json()["id"],
        metadata={"test_only": True},
    )
    running = run.start(datetime.now(UTC))
    completed = running.complete(
        successful_cases=1,
        failed_cases=0,
        at=datetime.now(UTC),
    )
    await repository.save(completed)
    return project_id, dataset_response.json()["id"], run.id


@pytest.mark.asyncio
async def test_api_promotes_gets_and_replaces_active_baseline(
    api_client: AsyncClient,
    integration_session: AsyncSession,
) -> None:
    project_id, dataset_id, first_run_id = await _create_targets(
        api_client,
        integration_session,
        suffix="replace",
    )
    first = await api_client.post(
        f"/projects/{project_id}/baseline",
        json={"evaluation_run_id": first_run_id, "created_by": "owner-one"},
    )
    repository = SqlAlchemyEvaluationRunRepository(integration_session)
    second_run = await repository.create(
        experiment_id=1,
        dataset_id=dataset_id,
        metadata={"test_only": True},
    )
    running = second_run.start(datetime.now(UTC))
    await repository.save(
        running.complete(
            successful_cases=1,
            failed_cases=0,
            at=datetime.now(UTC),
        )
    )
    second = await api_client.post(
        f"/projects/{project_id}/baseline",
        json={"evaluation_run_id": second_run.id, "created_by": "owner-two"},
    )
    current = await api_client.get(f"/projects/{project_id}/baseline")

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["evaluation_run_id"] == second_run.id
    assert current.json() == second.json()


@pytest.mark.asyncio
async def test_api_rejects_pending_and_cross_project_runs(
    api_client: AsyncClient,
    integration_session: AsyncSession,
) -> None:
    project_id, dataset_id, completed_run_id = await _create_targets(
        api_client,
        integration_session,
        suffix="validation",
    )
    repository = SqlAlchemyEvaluationRunRepository(integration_session)
    pending = await repository.create(
        experiment_id=1,
        dataset_id=dataset_id,
        metadata={"test_only": True},
    )
    other_project_response = await api_client.post(
        "/projects",
        json={"name": "Other", "slug": "baseline-other"},
    )

    pending_response = await api_client.post(
        f"/projects/{project_id}/baseline",
        json={"evaluation_run_id": pending.id, "created_by": "owner"},
    )
    mismatch_response = await api_client.post(
        f"/projects/{other_project_response.json()['id']}/baseline",
        json={"evaluation_run_id": completed_run_id, "created_by": "owner"},
    )

    assert pending_response.status_code == 409
    assert mismatch_response.status_code == 422


@pytest.mark.asyncio
async def test_api_returns_not_found_for_missing_project_run_or_baseline(
    api_client: AsyncClient,
) -> None:
    project_response = await api_client.post(
        "/projects",
        json={"name": "Empty", "slug": "baseline-empty"},
    )
    project_id = project_response.json()["id"]

    missing_run = await api_client.post(
        f"/projects/{project_id}/baseline",
        json={"evaluation_run_id": 999999, "created_by": "owner"},
    )
    missing_baseline = await api_client.get(f"/projects/{project_id}/baseline")
    missing_project = await api_client.get("/projects/999999/baseline")

    assert missing_run.status_code == 404
    assert missing_baseline.status_code == 404
    assert missing_project.status_code == 404
