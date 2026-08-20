"""Structured-output evaluator tests."""

from enum import StrEnum

import pytest
from pydantic import BaseModel, Field

from src.domain.evaluators import EvaluationCase, Evaluator
from src.infrastructure.evaluators.structured_output import (
    StructuredOutputEvaluator,
)


class ResponseKind(StrEnum):
    ANSWER = "answer"
    REFUSAL = "refusal"


class StructuredResponse(BaseModel):
    answer: str = Field(min_length=1)
    confidence: float
    kind: ResponseKind


@pytest.mark.asyncio
async def test_structured_output_evaluator_accepts_parsed_output() -> None:
    evaluator: Evaluator = StructuredOutputEvaluator(StructuredResponse)

    result = await evaluator.evaluate(
        EvaluationCase(
            input="question",
            structured_output={
                "answer": "result",
                "confidence": 0.9,
                "kind": "answer",
            },
        )
    )

    assert result.evaluator_name == "structured_output"
    assert result.evaluator_version == "1.0.0"
    assert result.metric_name == "structured_output_validity"
    assert result.score == 1.0
    assert result.passed is True
    assert result.details == {"status": "valid", "errors": []}


@pytest.mark.asyncio
async def test_structured_output_evaluator_accepts_raw_json() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            actual_output=(
                '{"answer":"result","confidence":0.9,"kind":"answer"}'
            ),
        )
    )

    assert result.score == 1.0


@pytest.mark.asyncio
async def test_structured_output_evaluator_rejects_missing_field() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            structured_output={"answer": "result", "kind": "answer"},
        )
    )

    assert result.details["status"] == "missing_field"
    assert result.details["errors"] == [
        {
            "path": ["confidence"],
            "category": "missing_field",
            "message": "Field required",
        }
    ]


@pytest.mark.asyncio
async def test_structured_output_evaluator_rejects_wrong_type_strictly() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            structured_output={
                "answer": "result",
                "confidence": "0.9",
                "kind": "answer",
            },
        )
    )

    assert result.score == 0.0
    assert result.passed is False
    assert result.details["status"] == "wrong_type"
    assert result.details["errors"][0]["path"] == ["confidence"]  # type: ignore[index]
    assert result.details["errors"][0]["category"] == "wrong_type"  # type: ignore[index]


@pytest.mark.asyncio
async def test_structured_output_evaluator_rejects_invalid_enum() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            structured_output={
                "answer": "result",
                "confidence": 0.9,
                "kind": "unknown",
            },
        )
    )

    assert result.details["status"] == "invalid_enum"
    assert result.details["errors"][0]["category"] == "invalid_enum"  # type: ignore[index]


@pytest.mark.asyncio
async def test_structured_output_evaluator_rejects_parser_error() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(input="question", actual_output="{not-json")
    )

    assert result.details["status"] == "parser_error"
    assert result.details["errors"][0]["category"] == "parser_error"  # type: ignore[index]


@pytest.mark.asyncio
async def test_structured_output_evaluator_rejects_generic_invalid_value() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            structured_output={
                "answer": "",
                "confidence": 0.9,
                "kind": "answer",
            },
        )
    )

    assert result.details["status"] == "invalid"
    assert result.details["errors"][0]["category"] == "invalid"  # type: ignore[index]


@pytest.mark.asyncio
async def test_structured_output_evaluator_rejects_absent_output() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(input="question")
    )

    assert result.details == {
        "status": "invalid",
        "errors": [
            {
                "path": [],
                "category": "invalid",
                "message": "No structured output was provided",
            }
        ],
    }


@pytest.mark.asyncio
async def test_structured_output_evaluator_reports_all_errors_with_priority() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            structured_output={"answer": "", "kind": "unknown"},
        )
    )

    assert result.details["status"] == "missing_field"
    errors = result.details["errors"]
    assert isinstance(errors, list)
    assert {error["category"] for error in errors} == {
        "invalid",
        "missing_field",
        "invalid_enum",
    }


@pytest.mark.asyncio
async def test_structured_output_takes_precedence_over_raw_output() -> None:
    result = await StructuredOutputEvaluator(StructuredResponse).evaluate(
        EvaluationCase(
            input="question",
            actual_output="{not-json",
            structured_output={
                "answer": "result",
                "confidence": 0.9,
                "kind": "answer",
            },
        )
    )

    assert result.details["status"] == "valid"
