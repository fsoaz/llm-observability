"""Application-agnostic orchestration for executing evaluation runs."""

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from time import perf_counter
from typing import Literal, Protocol

from src.domain.datasets import JsonValue
from src.domain.evaluation_runs import EvaluationRun, EvaluationRunRepository
from src.domain.evaluators import (
    EvaluationCase,
    EvaluationResult,
    EvaluationResultRepository,
    Evaluator,
)
from src.domain.test_cases import TestCase, TestCaseRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ApplicationExecution:
    """Application output shaped for model-agnostic evaluator input."""

    actual_output: str | None = None
    retrieved_context_ids: list[str] = field(default_factory=list)
    retrieved_contexts: list[str] = field(default_factory=list)
    actual_tool_calls: list[dict[str, JsonValue]] = field(default_factory=list)
    structured_output: dict[str, JsonValue] | None = None
    metadata: dict[str, JsonValue] = field(default_factory=dict)


class ApplicationRunner(Protocol):
    """Pull-mode adapter contract for executing one persisted test case."""

    async def execute(self, test_case: TestCase) -> ApplicationExecution: ...


@dataclass(frozen=True, slots=True)
class EvaluationFailure:
    """One isolated runner or evaluator failure from an engine execution."""

    test_case_id: int
    phase: Literal["runner", "evaluator"]
    error_type: str
    evaluator_name: str | None = None


@dataclass(frozen=True, slots=True)
class EvaluationEngineReport:
    """Completed run plus persisted results and isolated failures."""

    run: EvaluationRun
    results: list[EvaluationResult]
    failures: list[EvaluationFailure]


class EvaluationEngine:
    """Execute a pending run without coupling evaluators to an application."""

    def __init__(
        self,
        *,
        run_repository: EvaluationRunRepository,
        test_case_repository: TestCaseRepository,
        result_repository: EvaluationResultRepository,
        runner: ApplicationRunner,
        evaluators: list[Evaluator],
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self.run_repository = run_repository
        self.test_case_repository = test_case_repository
        self.result_repository = result_repository
        self.runner = runner
        self.evaluators = list(evaluators)
        self.clock = clock or _utc_now

    async def execute(self, run_id: int) -> EvaluationEngineReport:
        pending = await self.run_repository.get(run_id)
        if pending is None:
            raise ValueError(f"Evaluation run {run_id} not found")
        running = await self.run_repository.save(pending.start(self.clock()))

        results: list[EvaluationResult] = []
        failures: list[EvaluationFailure] = []
        successful_cases = 0
        failed_cases = 0

        try:
            test_cases = await self.test_case_repository.list_by_dataset(
                running.dataset_id
            )
            for test_case in test_cases:
                try:
                    execution = await self.runner.execute(test_case)
                except Exception as exc:
                    failed_cases += 1
                    failure = EvaluationFailure(
                        test_case_id=test_case.id,
                        phase="runner",
                        error_type=type(exc).__name__,
                    )
                    failures.append(failure)
                    self._log_failure(running, failure)
                    continue

                successful_cases += 1
                evaluation_case = self._build_case(test_case, execution)
                for evaluator in self.evaluators:
                    started = perf_counter()
                    evaluator_failed = False
                    try:
                        result = await evaluator.evaluate(evaluation_case)
                    except Exception as exc:
                        evaluator_failed = True
                        failure = EvaluationFailure(
                            test_case_id=test_case.id,
                            phase="evaluator",
                            evaluator_name=evaluator.name,
                            error_type=type(exc).__name__,
                        )
                        failures.append(failure)
                        result = EvaluationResult(
                            evaluator_name=evaluator.name,
                            evaluator_version=evaluator.version,
                            metric_name=f"{evaluator.name}_error"[:255],
                            score=0.0,
                            passed=False,
                            details={
                                "status": "error",
                                "error_type": failure.error_type,
                            },
                        )
                        self._log_failure(running, failure)

                    bound_result = result.model_copy(
                        update={
                            "evaluation_run_id": running.id,
                            "test_case_id": test_case.id,
                        }
                    )
                    persisted = await self.result_repository.create(bound_result)
                    results.append(persisted)
                    logger.info(
                        "evaluation_result_recorded",
                        extra={
                            "run_id": running.id,
                            "dataset_id": running.dataset_id,
                            "experiment_id": running.experiment_id,
                            "test_case_id": test_case.id,
                            "evaluator": evaluator.name,
                            "duration_ms": (perf_counter() - started) * 1000,
                            "status": "error" if evaluator_failed else "completed",
                        },
                    )

            completed = await self.run_repository.save(
                running.complete(
                    successful_cases=successful_cases,
                    failed_cases=failed_cases,
                    at=self.clock(),
                )
            )
        except Exception:
            await self.run_repository.save(running.fail(self.clock()))
            raise

        return EvaluationEngineReport(
            run=completed,
            results=results,
            failures=failures,
        )

    @staticmethod
    def _build_case(
        test_case: TestCase,
        execution: ApplicationExecution,
    ) -> EvaluationCase:
        return EvaluationCase(
            input=test_case.input,
            expected_output=test_case.expected_output,
            actual_output=execution.actual_output,
            expected_context_ids=test_case.expected_context_ids,
            retrieved_context_ids=execution.retrieved_context_ids,
            retrieved_contexts=execution.retrieved_contexts,
            actual_tool_calls=execution.actual_tool_calls,
            structured_output=execution.structured_output,
            expected_metadata=test_case.metadata,
            metadata=execution.metadata,
        )

    @staticmethod
    def _log_failure(run: EvaluationRun, failure: EvaluationFailure) -> None:
        logger.warning(
            "evaluation_component_failed",
            extra={
                "run_id": run.id,
                "dataset_id": run.dataset_id,
                "experiment_id": run.experiment_id,
                "test_case_id": failure.test_case_id,
                "evaluator": failure.evaluator_name,
                "status": "failed",
                "error_type": failure.error_type,
            },
        )


def _utc_now() -> datetime:
    return datetime.now(UTC)
