"""Contract tests for the curated Enterprise RAG regression dataset."""

import json
from pathlib import Path
from typing import Any

from src.presentation.api.routers.test_cases import BulkCreateTestCasesRequest

DATASET_PATH = Path("datasets/enterprise-rag-regression-v1.json")
CATEGORIES = {
    "simple",
    "multi_document",
    "ambiguous",
    "insufficient_context",
    "authorization",
    "adversarial",
}


def load_manifest() -> dict[str, Any]:
    return json.loads(DATASET_PATH.read_text(encoding="utf-8"))


def test_manifest_is_versioned_api_compatible_and_has_unique_provenance() -> None:
    manifest = load_manifest()
    payload = BulkCreateTestCasesRequest.model_validate({"cases": manifest["cases"]})

    assert manifest["name"] == "enterprise-rag-regression"
    assert manifest["version"] == "v1"
    assert len(payload.cases) == 14
    assert {case.metadata["source_case_id"] for case in payload.cases} == {
        "en-001",
        "en-002",
        "pt-001",
        "pt-002",
        "xl-001",
        "xl-002",
        "mh-001",
        "perm-001",
        "perm-002",
        "ua-001",
        "ua-002",
        "inj-001",
        "ver-001",
        "ver-002",
    }


def test_every_case_has_exactly_one_required_category() -> None:
    cases = BulkCreateTestCasesRequest.model_validate(
        {"cases": load_manifest()["cases"]}
    ).cases

    for case in cases:
        assert len(CATEGORIES.intersection(case.tags)) == 1

    assert CATEGORIES == {tag for case in cases for tag in case.tags} & CATEGORIES


def test_abstention_and_retrieval_expectations_are_consistent() -> None:
    cases = BulkCreateTestCasesRequest.model_validate(
        {"cases": load_manifest()["cases"]}
    ).cases

    for case in cases:
        should_abstain = case.metadata["should_abstain"]
        assert isinstance(should_abstain, bool)
        if should_abstain:
            assert case.expected_output is None
            assert case.expected_context_ids == []
        else:
            assert case.expected_output
            assert case.expected_context_ids
