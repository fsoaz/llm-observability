"""Experiment API integration tests."""

import pytest
from httpx import AsyncClient


async def create_project(api_client: AsyncClient) -> int:
    response = await api_client.post(
        "/projects", json={"name": "Enterprise RAG", "slug": "enterprise-rag"}
    )
    return int(response.json()["id"])


@pytest.mark.asyncio
async def test_api_creates_lists_and_gets_experiment(api_client: AsyncClient) -> None:
    project_id = await create_project(api_client)
    payload = {
        "name": "Reranker",
        "configuration": {"top_k": 20, "reranker": {"enabled": True}},
        "git_commit": "abc123",
        "prompt_version": "prompt-v2",
        "model": "gpt-5",
    }
    create_response = await api_client.post(
        f"/projects/{project_id}/experiments", json=payload
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["configuration"] == payload["configuration"]
    assert (await api_client.get(f"/projects/{project_id}/experiments")).json() == [
        created
    ]
    assert (await api_client.get(f"/experiments/{created['id']}")).json() == created


@pytest.mark.asyncio
async def test_api_validates_and_returns_not_found(api_client: AsyncClient) -> None:
    missing_project = await api_client.post(
        "/projects/999999/experiments",
        json={
            "name": "Baseline",
            "git_commit": "abc",
            "prompt_version": "v1",
            "model": "model",
        },
    )
    missing_experiment = await api_client.get("/experiments/999999")
    project_id = await create_project(api_client)
    invalid = await api_client.post(
        f"/projects/{project_id}/experiments",
        json={"name": "", "git_commit": "", "prompt_version": "", "model": ""},
    )
    assert missing_project.status_code == 404
    assert missing_experiment.status_code == 404
    assert invalid.status_code == 422
