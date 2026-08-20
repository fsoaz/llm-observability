"""Dataset API integration tests."""

import pytest
from httpx import AsyncClient


async def create_project(api_client: AsyncClient) -> int:
    response = await api_client.post(
        "/projects",
        json={"name": "Enterprise RAG", "slug": "enterprise-rag"},
    )
    assert response.status_code == 201
    return int(response.json()["id"])


@pytest.mark.asyncio
async def test_datasets_api_create_versions_list_and_get(
    api_client: AsyncClient,
) -> None:
    project_id = await create_project(api_client)
    first_response = await api_client.post(
        f"/projects/{project_id}/datasets",
        json={
            "name": "Regression",
            "version": "v1",
            "metadata": {"owner": "quality"},
        },
    )
    second_response = await api_client.post(
        f"/projects/{project_id}/datasets",
        json={"name": "Regression", "version": "v2"},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    first = first_response.json()
    second = second_response.json()
    assert first["version"] == "v1"
    assert second["version"] == "v2"
    assert first["metadata"] == {"owner": "quality"}

    list_response = await api_client.get(f"/projects/{project_id}/datasets")
    assert list_response.status_code == 200
    assert list_response.json() == [first, second]

    get_response = await api_client.get(f"/datasets/{first['id']}")
    assert get_response.status_code == 200
    assert get_response.json() == first


@pytest.mark.asyncio
async def test_datasets_api_rejects_duplicate_version(
    api_client: AsyncClient,
) -> None:
    project_id = await create_project(api_client)
    payload = {"name": "Regression", "version": "v1"}
    assert (
        await api_client.post(f"/projects/{project_id}/datasets", json=payload)
    ).status_code == 201

    response = await api_client.post(
        f"/projects/{project_id}/datasets",
        json=payload,
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_datasets_api_returns_not_found_for_missing_resources(
    api_client: AsyncClient,
) -> None:
    create_response = await api_client.post(
        "/projects/999999/datasets",
        json={"name": "Regression", "version": "v1"},
    )
    list_response = await api_client.get("/projects/999999/datasets")
    get_response = await api_client.get("/datasets/999999")

    assert create_response.status_code == 404
    assert list_response.status_code == 404
    assert get_response.status_code == 404
