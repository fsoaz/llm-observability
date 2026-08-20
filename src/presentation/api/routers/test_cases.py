"""Test-case API endpoints."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, JsonValue
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.test_cases import (
    bulk_create_test_cases,
    create_test_case,
    list_test_cases,
)
from src.domain.datasets import DatasetNotFoundError
from src.domain.test_cases import NewTestCase, TestCase
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
)
from src.infrastructure.persistence.test_case_repository import (
    SqlAlchemyTestCaseRepository,
)

router = APIRouter(prefix="/datasets/{dataset_id}/cases", tags=["test-cases"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


class CreateTestCaseRequest(BaseModel):
    """Test-case creation payload."""

    model_config = ConfigDict(str_strip_whitespace=True)

    input: str = Field(min_length=1)
    expected_output: str | None = None
    expected_context_ids: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, JsonValue] = Field(default_factory=dict)

    def to_domain(self) -> NewTestCase:
        return NewTestCase(
            input=self.input,
            expected_output=self.expected_output,
            expected_context_ids=self.expected_context_ids,
            tags=self.tags,
            metadata=self.metadata,
        )


class BulkCreateTestCasesRequest(BaseModel):
    """Bounded bulk-import payload."""

    cases: list[CreateTestCaseRequest] = Field(min_length=1, max_length=1000)


class TestCaseResponse(BaseModel):
    """Public test-case representation."""

    id: int
    dataset_id: int
    input: str
    expected_output: str | None
    expected_context_ids: list[str]
    tags: list[str]
    metadata: dict[str, JsonValue]
    created_at: datetime

    @classmethod
    def from_domain(cls, case: TestCase) -> "TestCaseResponse":
        return cls(
            id=case.id,
            dataset_id=case.dataset_id,
            input=case.input,
            expected_output=case.expected_output,
            expected_context_ids=case.expected_context_ids,
            tags=case.tags,
            metadata=case.metadata,
            created_at=case.created_at,
        )


def repositories(
    session: AsyncSession,
) -> tuple[SqlAlchemyTestCaseRepository, SqlAlchemyDatasetRepository]:
    return SqlAlchemyTestCaseRepository(session), SqlAlchemyDatasetRepository(session)


@router.post("", response_model=TestCaseResponse, status_code=status.HTTP_201_CREATED)
async def create_test_case_endpoint(
    dataset_id: int,
    request: CreateTestCaseRequest,
    session: SessionDependency,
) -> TestCaseResponse:
    case_repository, dataset_repository = repositories(session)
    try:
        case = await create_test_case(
            case_repository,
            dataset_repository,
            dataset_id,
            request.to_domain(),
        )
    except DatasetNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return TestCaseResponse.from_domain(case)


@router.post(
    "/bulk",
    response_model=list[TestCaseResponse],
    status_code=status.HTTP_201_CREATED,
)
async def bulk_create_test_cases_endpoint(
    dataset_id: int,
    request: BulkCreateTestCasesRequest,
    session: SessionDependency,
) -> list[TestCaseResponse]:
    case_repository, dataset_repository = repositories(session)
    try:
        cases = await bulk_create_test_cases(
            case_repository,
            dataset_repository,
            dataset_id,
            [case.to_domain() for case in request.cases],
        )
    except DatasetNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return [TestCaseResponse.from_domain(case) for case in cases]


@router.get("", response_model=list[TestCaseResponse])
async def list_test_cases_endpoint(
    dataset_id: int,
    session: SessionDependency,
    tag: Annotated[str | None, Query(min_length=1)] = None,
) -> list[TestCaseResponse]:
    case_repository, dataset_repository = repositories(session)
    try:
        cases = await list_test_cases(
            case_repository,
            dataset_repository,
            dataset_id,
            tag=tag,
        )
    except DatasetNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return [TestCaseResponse.from_domain(case) for case in cases]
