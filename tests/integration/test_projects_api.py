"""Project API integration tests."""

from datetime import datetime

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_projects_api_create_list_and_get(api_client: AsyncClient) -> None:
    create_response = await api_client.post(
        "/projects",
        json={
            "name": "Enterprise RAG",
            "slug": "enterprise-rag",
            "description": "Enterprise retrieval application",
        },
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] > 0
    assert created["slug"] == "enterprise-rag"
    assert datetime.fromisoformat(created["created_at"]).tzinfo is not None

    list_response = await api_client.get("/projects")
    assert list_response.status_code == 200
    assert list_response.json() == [created]

    get_response = await api_client.get(f"/projects/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json() == created


@pytest.mark.asyncio
async def test_projects_api_returns_not_found(api_client: AsyncClient) -> None:
    response = await api_client.get("/projects/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Project not found"}


@pytest.mark.asyncio
async def test_projects_api_rejects_duplicate_slug(api_client: AsyncClient) -> None:
    payload = {"name": "Enterprise RAG", "slug": "enterprise-rag"}
    assert (await api_client.post("/projects", json=payload)).status_code == 201

    response = await api_client.post("/projects", json=payload)

    assert response.status_code == 409
    assert response.json() == {
        "detail": "A project with slug 'enterprise-rag' already exists"
    }


@pytest.mark.asyncio
async def test_projects_api_validates_slug(api_client: AsyncClient) -> None:
    response = await api_client.post(
        "/projects",
        json={"name": "Invalid", "slug": "Not Valid"},
    )

    assert response.status_code == 422
