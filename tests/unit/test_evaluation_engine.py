"""Evaluation-engine orchestration and failure-isolation tests."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest

from src.application.evaluation_engine import (
    ApplicationExecution,
    EvaluationEngine,
)
from src.domain.evaluation_runs import (
    EvaluationRun,
    EvaluationRunStatus,
)
from src.domain.evaluators import EvaluationCase, EvaluationResult
from src.domain.test_cases import NewTestCase
from src.domain.test_cases import TestCase as DomainTestCase


class FakeRunRepository:
    def __init__(self, run: EvaluationRun | None) -> None:
        self.run = run
        self.saved: list[EvaluationRun] = []

    async def create(self, **kwargs: object) -> EvaluationRun:
        raise AssertionError("not used")

    async def get(self, run_id: int) -> EvaluationRun | None:
        if self.run is not None and self.run.id == run_id:
            return self.run
        return None

    async def save(self, run: EvaluationRun) -> EvaluationRun:
        self.run = run
        self.saved.append(run)
        return run


class FakeTestCaseRepository:
    def __init__(self, cases: list[DomainTestCase]) -> None:
        self.cases = cases

    async def create(self, dataset_id: int, case: NewTestCase) -> DomainTestCase:
        raise AssertionError("not used")

    async def bulk_create(
        self, dataset_id: int, cases: list[NewTestCase]
    ) -> list[DomainTestCase]:
        raise AssertionError("not used")

    async def list_by_dataset(
        self, dataset_id: int, *, tag: str | None = None
    ) -> list[DomainTestCase]:
        return [case for case in self.cases if case.dataset_id == dataset_id]


class FakeResultRepository:
    def __init__(self, *, fail: bool = False) -> None:
        self.results: list[EvaluationResult] = []
        self.fail = fail

    async def create(self, result: EvaluationResult) -> EvaluationResult:
        if self.fail:
            raise RuntimeError("database unavailable")
        persisted = result.model_copy(update={"id": len(self.results) + 1})
        self.results.append(persisted)
        return persisted

    async def list_by_run(self, run_id: int) -> list[EvaluationResult]:
        return [result for result in self.results if result.evaluation_run_id == run_id]


class FakeRunner:
    def __init__(self, failing_case_ids: set[int] | None = None) -> None:
        self.failing_case_ids = failing_case_ids or set()

    async def execute(self, test_case: DomainTestCase) -> ApplicationExecution:
        if test_case.id in self.failing_case_ids:
            raise RuntimeError("application failed")
        return ApplicationExecution(
            actual_output=f"answer-{test_case.id}",
            retrieved_context_ids=["expected"],
            retrieved_contexts=["context"],
            structured_output={"answer": "ok"},
            metadata={"total_ms": 10.0},
        )


class PassingEvaluator:
    name = "passing"
    version = "1.0.0"

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="passing_score",
            score=1.0,
            passed=True,
            details={"actual_output": case.actual_output},
        )


class FailingEvaluator:
    name = "failing"
    version = "1.0.0"

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        raise ValueError("bad evaluator")


class CapturingEvaluator:
    name = "capturing"
    version = "1.0.0"

    def __init__(self) -> None:
        self.case: EvaluationCase | None = None

    async def evaluate(self, case: EvaluationCase) -> EvaluationResult:
        self.case = case
        return EvaluationResult(
            evaluator_name=self.name,
            evaluator_version=self.version,
            metric_name="captured",
            score=1.0,
            passed=True,
        )


def _pending_run() -> EvaluationRun:
    return EvaluationRun(
        id=1,
        experiment_id=2,
        dataset_id=3,
        status=EvaluationRunStatus.PENDING,
        started_at=None,
        completed_at=None,
        total_cases=0,
        successful_cases=0,
        failed_cases=0,
        metadata={},
    )


def _test_case(case_id: int) -> DomainTestCase:
    return DomainTestCase(
        id=case_id,
        dataset_id=3,
        input=f"question-{case_id}",
        expected_output="expected answer",
        expected_context_ids=["expected"],
        tags=["test"],
        metadata={"locale": "en"},
        created_at=datetime.now(UTC),
    )


def _clock() -> Callable[[], datetime]:
    values = iter(
        [datetime(2026, 8, 20, tzinfo=UTC), datetime(2026, 8, 20, 0, 1, tzinfo=UTC)]
    )
    return lambda: next(values)


@pytest.mark.asyncio
async def test_engine_isolates_evaluator_failure_and_persists_other_results() -> None:
    run_repository = FakeRunRepository(_pending_run())
    result_repository = FakeResultRepository()
    engine = EvaluationEngine(
        run_repository=run_repository,
        test_case_repository=FakeTestCaseRepository([_test_case(10)]),
        result_repository=result_repository,
        runner=FakeRunner(),
        evaluators=[PassingEvaluator(), FailingEvaluator(), PassingEvaluator()],
        clock=_clock(),
    )

    report = await engine.execute(1)

    assert report.run.status is EvaluationRunStatus.COMPLETED
    assert report.run.successful_cases == 1
    assert report.run.failed_cases == 0
    assert [result.metric_name for result in report.results] == [
        "passing_score",
        "failing_error",
        "passing_score",
    ]
    assert all(result.evaluation_run_id == 1 for result in report.results)
    assert all(result.test_case_id == 10 for result in report.results)
    assert report.results[1].passed is False
    assert report.results[1].details == {
        "status": "error",
        "error_type": "ValueError",
    }
    assert len(report.failures) == 1
    assert report.failures[0].evaluator_name == "failing"


@pytest.mark.asyncio
async def test_engine_builds_case_without_application_identity() -> None:
    evaluator = CapturingEvaluator()
    engine = EvaluationEngine(
        run_repository=FakeRunRepository(_pending_run()),
        test_case_repository=FakeTestCaseRepository([_test_case(10)]),
        result_repository=FakeResultRepository(),
        runner=FakeRunner(),
        evaluators=[evaluator],
        clock=_clock(),
    )

    await engine.execute(1)

    assert evaluator.case is not None
    assert evaluator.case.input == "question-10"
    assert evaluator.case.expected_output == "expected answer"
    assert evaluator.case.actual_output == "answer-10"
    assert evaluator.case.expected_metadata == {"locale": "en"}
    assert evaluator.case.metadata == {"total_ms": 10.0}


@pytest.mark.asyncio
async def test_engine_continues_after_runner_failure_and_counts_cases() -> None:
    engine = EvaluationEngine(
        run_repository=FakeRunRepository(_pending_run()),
        test_case_repository=FakeTestCaseRepository(
            [_test_case(10), _test_case(11)]
        ),
        result_repository=FakeResultRepository(),
        runner=FakeRunner({10}),
        evaluators=[PassingEvaluator()],
        clock=_clock(),
    )

    report = await engine.execute(1)

    assert report.run.status is EvaluationRunStatus.COMPLETED
    assert report.run.total_cases == 2
    assert report.run.successful_cases == 1
    assert report.run.failed_cases == 1
    assert [result.test_case_id for result in report.results] == [11]
    assert report.failures[0].phase == "runner"


@pytest.mark.asyncio
async def test_engine_marks_run_failed_on_fatal_persistence_error() -> None:
    run_repository = FakeRunRepository(_pending_run())
    now = datetime(2026, 8, 20, tzinfo=UTC)
    times = iter([now, now + timedelta(seconds=1)])
    engine = EvaluationEngine(
        run_repository=run_repository,
        test_case_repository=FakeTestCaseRepository([_test_case(10)]),
        result_repository=FakeResultRepository(fail=True),
        runner=FakeRunner(),
        evaluators=[PassingEvaluator()],
        clock=lambda: next(times),
    )

    with pytest.raises(RuntimeError, match="database unavailable"):
        await engine.execute(1)

    assert run_repository.run is not None
    assert run_repository.run.status is EvaluationRunStatus.FAILED


@pytest.mark.asyncio
async def test_engine_rejects_missing_run() -> None:
    engine = EvaluationEngine(
        run_repository=FakeRunRepository(None),
        test_case_repository=FakeTestCaseRepository([]),
        result_repository=FakeResultRepository(),
        runner=FakeRunner(),
        evaluators=[],
    )

    with pytest.raises(ValueError, match="Evaluation run 99 not found"):
        await engine.execute(99)
