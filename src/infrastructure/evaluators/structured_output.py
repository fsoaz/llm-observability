"""Deterministic structured-output validation with Pydantic schemas."""

import json
from typing import Literal

from pydantic import BaseModel, ValidationError
from pydantic_core import ErrorDetails

from src.domain.datasets import JsonValue
from src.domain.evaluators import EvaluationCase, EvaluationResult

FailureCategory = Literal[
    "invalid",
    "missing_field",
    "wrong_type",
    "invalid_enum",
    "parser_error",
]
Status = Literal[
    "valid",
    "invalid",
    "missing_field",
    "wrong_type",
    "invalid_enum",
    "parser_error",
]

_CATEGORY_PRIORITY: tuple[FailureCategory, ...] = (
    "parser_error",
    "missing_field",
    "wrong_type",
    "invalid_enum",
    "invalid",
)


class StructuredOutputEvaluator:
    """Validate a parsed object or raw JSON against a Pydantic model."""

    name = "structured_output"
    version = "1.0.0"

    def __init__(self, schema: type[BaseModel]) -> None:
        self.schema = schema

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        if case.structured_output is not None:
            payload = json.dumps(case.structured_output)
        elif case.actual_output is not None:
            payload = case.actual_output
        else:
            return self._invalid_result(
                status="invalid",
                errors=[
                    {
                        "path": [],
                        "category": "invalid",
                        "message": "No structured output was provided",
                    }
                ],
            )

        try:
            self.schema.model_validate_json(payload, strict=True)
        except ValidationError as exc:
            errors = [self._normalize_error(error) for error in exc.errors()]
            categories = {error["category"] for error in errors}
            status = next(
                category
                for category in _CATEGORY_PRIORITY
                if category in categories
            )
            return self._invalid_result(status=status, errors=errors)

        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="structured_output_validity",
            score=1.0,
            passed=True,
            details={"status": "valid", "errors": []},
        )

    def _invalid_result(
        self,
        *,
        status: FailureCategory,
        errors: list[dict[str, JsonValue]],
    ) -> EvaluationResult:
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="structured_output_validity",
            score=0.0,
            passed=False,
            details={"status": status, "errors": errors},
        )

    @staticmethod
    def _normalize_error(error: ErrorDetails) -> dict[str, JsonValue]:
        error_type = error["type"]
        category = StructuredOutputEvaluator._category_for(error_type)
        return {
            "path": list(error["loc"]),
            "category": category,
            "message": error["msg"],
        }

    @staticmethod
    def _category_for(error_type: str) -> FailureCategory:
        if error_type == "json_invalid":
            return "parser_error"
        if error_type == "missing":
            return "missing_field"
        if error_type == "enum":
            return "invalid_enum"
        if error_type.endswith(("_type", "_parsing")):
            return "wrong_type"
        return "invalid"
