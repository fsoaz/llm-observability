"""Test-case API integration tests."""

import json
from pathlib import Path

import pytest
from httpx import AsyncClient


async def create_dataset(api_client: AsyncClient) -> int:
    project_response = await api_client.post(
        "/projects",
        json={"name": "Enterprise RAG", "slug": "enterprise-rag"},
    )
    project_id = project_response.json()["id"]
    dataset_response = await api_client.post(
        f"/projects/{project_id}/datasets",
        json={"name": "Regression", "version": "v1"},
    )
    assert dataset_response.status_code == 201
    return int(dataset_response.json()["id"])


@pytest.mark.asyncio
async def test_api_creates_single_and_bulk_cases_and_filters_tags(
    api_client: AsyncClient,
) -> None:
    dataset_id = await create_dataset(api_client)
    single_response = await api_client.post(
        f"/datasets/{dataset_id}/cases",
        json={
            "input": "What is the refund policy?",
            "expected_output": "Refunds are available within 30 days.",
            "expected_context_ids": ["refund-policy"],
            "tags": ["policy", "easy"],
            "metadata": {"locale": "en"},
        },
    )
    bulk_response = await api_client.post(
        f"/datasets/{dataset_id}/cases/bulk",
        json={
            "cases": [
                {"input": "Security scenario", "tags": ["security"]},
                {"input": "Another policy question", "tags": ["policy"]},
            ]
        },
    )

    assert single_response.status_code == 201
    assert single_response.json()["expected_context_ids"] == ["refund-policy"]
    assert bulk_response.status_code == 201
    assert len(bulk_response.json()) == 2

    list_response = await api_client.get(f"/datasets/{dataset_id}/cases")
    policy_response = await api_client.get(
        f"/datasets/{dataset_id}/cases",
        params={"tag": "policy"},
    )
    assert len(list_response.json()) == 3
    assert len(policy_response.json()) == 2
    assert all("policy" in case["tags"] for case in policy_response.json())


@pytest.mark.asyncio
async def test_api_rejects_invalid_and_empty_bulk_requests(
    api_client: AsyncClient,
) -> None:
    dataset_id = await create_dataset(api_client)

    invalid_case = await api_client.post(
        f"/datasets/{dataset_id}/cases",
        json={"input": "", "tags": ["easy"]},
    )
    empty_bulk = await api_client.post(
        f"/datasets/{dataset_id}/cases/bulk",
        json={"cases": []},
    )

    assert invalid_case.status_code == 422
    assert empty_bulk.status_code == 422


@pytest.mark.asyncio
async def test_api_returns_not_found_for_missing_dataset(
    api_client: AsyncClient,
) -> None:
    create_response = await api_client.post(
        "/datasets/999999/cases",
        json={"input": "question"},
    )
    list_response = await api_client.get("/datasets/999999/cases")

    assert create_response.status_code == 404
    assert list_response.status_code == 404


@pytest.mark.asyncio
async def test_api_imports_enterprise_rag_regression_v1(
    api_client: AsyncClient,
) -> None:
    manifest = json.loads(
        Path("datasets/enterprise-rag-regression-v1.json").read_text(
            encoding="utf-8"
        )
    )
    project_response = await api_client.post(
        "/projects",
        json={
            "name": "Enterprise RAG Dataset Import",
            "slug": "enterprise-rag-import",
        },
    )
    dataset_response = await api_client.post(
        f"/projects/{project_response.json()['id']}/datasets",
        json={
            "name": manifest["name"],
            "version": manifest["version"],
            "metadata": {"source": manifest["source"]},
        },
    )
    dataset_id = dataset_response.json()["id"]

    response = await api_client.post(
        f"/datasets/{dataset_id}/cases/bulk",
        json={"cases": manifest["cases"]},
    )

    assert response.status_code == 201
    assert len(response.json()) == 14
    assert {case["metadata"]["source_case_id"] for case in response.json()} == {
        case["metadata"]["source_case_id"] for case in manifest["cases"]
    }
