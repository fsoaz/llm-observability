"""Evaluation-run API endpoints."""

from datetime import datetime
from typing import Annotated, Literal, cast

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field, JsonValue, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.aggregation import MetricAggregation, aggregate_results
from src.application.evaluation_engine import ApplicationRunner, EvaluationEngine
from src.application.evaluation_runs import (
    CreateEvaluationRunCommand,
    EvaluationTargetMismatchError,
    EvaluationTargetNotFoundError,
)
from src.application.quality_gate import (
    GateViolation,
    QualityGate,
    QualityGateDecision,
    QualityGatePolicy,
)
from src.application.regression_detector import (
    ComparisonRunNotCompletedError,
    ComparisonRunNotFoundError,
    ComparisonTargetMismatchError,
    InactiveBaselineError,
    RegressionDelta,
    RegressionDetector,
    load_comparison,
)
from src.application.run_evaluation import run_evaluation
from src.config import get_settings
from src.domain.evaluation_runs import EvaluationRun, EvaluationRunStatus
from src.domain.evaluators import EvaluationResult, Evaluator
from src.infrastructure.application_runners.enterprise_rag import EnterpriseRAGRunner
from src.infrastructure.evaluators.latency import LatencyEvaluator
from src.infrastructure.evaluators.mrr import MRREvaluator
from src.infrastructure.evaluators.ndcg import NDCGEvaluator
from src.infrastructure.evaluators.retrieval_recall import RetrievalRecallEvaluator
from src.infrastructure.persistence.baseline_repository import (
    SqlAlchemyBaselineRepository,
)
from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
)
from src.infrastructure.persistence.evaluation_result_repository import (
    SqlAlchemyEvaluationResultRepository,
)
from src.infrastructure.persistence.evaluation_run_repository import (
    SqlAlchemyEvaluationRunRepository,
)
from src.infrastructure.persistence.experiment_repository import (
    SqlAlchemyExperimentRepository,
)
from src.infrastructure.persistence.test_case_repository import (
    SqlAlchemyTestCaseRepository,
)

router = APIRouter(prefix="/evaluation-runs", tags=["evaluation-runs"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


def get_application_runner(request: Request) -> ApplicationRunner:
    """Return the configured Pull-mode adapter or reject execution."""

    runner = getattr(request.app.state, "application_runner", None)
    if runner is None:
        try:
            settings = get_settings()
        except ValidationError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Application runner is not configured",
            ) from exc
        if settings.enterprise_rag_base_url is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Application runner is not configured",
            )
        try:
            runner = EnterpriseRAGRunner.from_settings(settings)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Enterprise RAG adapter configuration is invalid",
            ) from exc
        request.app.state.application_runner = runner
    return cast(ApplicationRunner, runner)


def get_evaluator_suite(request: Request) -> list[Evaluator]:
    """Return the configured evaluator suite or reject execution."""

    evaluators = getattr(request.app.state, "evaluators", None)
    if not evaluators:
        try:
            settings = get_settings()
        except ValidationError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Evaluator suite is not configured",
            ) from exc
        if settings.enterprise_rag_base_url is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Evaluator suite is not configured",
            )
        evaluators = [
            RetrievalRecallEvaluator(5),
            MRREvaluator(),
            NDCGEvaluator(5),
            LatencyEvaluator("total_ms"),
        ]
        request.app.state.evaluators = evaluators
    return cast(list[Evaluator], list(evaluators))


RunnerDependency = Annotated[ApplicationRunner, Depends(get_application_runner)]
EvaluatorsDependency = Annotated[list[Evaluator], Depends(get_evaluator_suite)]


class CreateEvaluationRunRequest(BaseModel):
    experiment_id: int = Field(gt=0)
    dataset_id: int = Field(gt=0)
    metadata: dict[str, JsonValue] = Field(default_factory=dict)


class EvaluationRunResponse(BaseModel):
    id: int
    experiment_id: int
    dataset_id: int
    status: EvaluationRunStatus
    started_at: datetime | None
    completed_at: datetime | None
    total_cases: int
    successful_cases: int
    failed_cases: int
    metadata: dict[str, JsonValue]

    @classmethod
    def from_domain(cls, run: EvaluationRun) -> "EvaluationRunResponse":
        return cls(
            id=run.id,
            experiment_id=run.experiment_id,
            dataset_id=run.dataset_id,
            status=run.status,
            started_at=run.started_at,
            completed_at=run.completed_at,
            total_cases=run.total_cases,
            successful_cases=run.successful_cases,
            failed_cases=run.failed_cases,
            metadata=run.metadata,
        )


class EvaluationResultResponse(BaseModel):
    id: int
    evaluation_run_id: int
    test_case_id: int
    evaluator_name: str
    evaluator_version: str
    metric_name: str
    score: float
    passed: bool
    details: dict[str, JsonValue]
    created_at: datetime

    @classmethod
    def from_domain(cls, result: EvaluationResult) -> "EvaluationResultResponse":
        if (
            result.id is None
            or result.evaluation_run_id is None
            or result.test_case_id is None
        ):
            raise ValueError("API responses require persisted evaluation results")
        return cls(
            id=result.id,
            evaluation_run_id=result.evaluation_run_id,
            test_case_id=result.test_case_id,
            evaluator_name=result.evaluator_name,
            evaluator_version=result.evaluator_version,
            metric_name=result.metric_name,
            score=result.score,
            passed=result.passed,
            details=result.details,
            created_at=result.created_at,
        )


class MetricAggregationResponse(BaseModel):
    metric_name: str
    count: int
    mean: float
    median: float
    p50: float
    p90: float
    p95: float
    p99: float
    success_rate: float

    @classmethod
    def from_domain(
        cls,
        aggregation: MetricAggregation,
    ) -> "MetricAggregationResponse":
        return cls(
            metric_name=aggregation.metric_name,
            count=aggregation.count,
            mean=aggregation.mean,
            median=aggregation.median,
            p50=aggregation.p50,
            p90=aggregation.p90,
            p95=aggregation.p95,
            p99=aggregation.p99,
            success_rate=aggregation.success_rate,
        )


class RegressionDeltaResponse(BaseModel):
    metric: str
    baseline: float
    candidate: float
    delta: float
    max_allowed_drop: float
    regression: bool

    @classmethod
    def from_domain(cls, delta: RegressionDelta) -> "RegressionDeltaResponse":
        return cls(
            metric=delta.metric,
            baseline=delta.baseline,
            candidate=delta.candidate,
            delta=delta.delta,
            max_allowed_drop=delta.max_allowed_drop,
            regression=delta.regression,
        )


class GateViolationResponse(BaseModel):
    metric: str
    actual: float | None
    required: str
    category: str

    @classmethod
    def from_domain(cls, violation: GateViolation) -> "GateViolationResponse":
        return cls(
            metric=violation.metric,
            actual=violation.actual,
            required=violation.required,
            category=violation.category,
        )


class QualityGateResponse(BaseModel):
    passed: bool
    violations: list[GateViolationResponse]
    outcome: Literal["PASS", "FAIL", "INCONCLUSIVE"] | None = None

    @classmethod
    def from_domain(
        cls, decision: QualityGateDecision, *, include_outcome: bool
    ) -> "QualityGateResponse":
        return cls(
            passed=decision.passed,
            outcome=decision.outcome if include_outcome else None,
            violations=[
                GateViolationResponse.from_domain(item) for item in decision.violations
            ],
        )


@router.post(
    "",
    response_model=EvaluationRunResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_and_execute_run_endpoint(
    request: CreateEvaluationRunRequest,
    session: SessionDependency,
    runner: RunnerDependency,
    evaluators: EvaluatorsDependency,
) -> EvaluationRunResponse:
    run_repository = SqlAlchemyEvaluationRunRepository(session)
    result_repository = SqlAlchemyEvaluationResultRepository(session)
    engine = EvaluationEngine(
        run_repository=run_repository,
        test_case_repository=SqlAlchemyTestCaseRepository(session),
        result_repository=result_repository,
        runner=runner,
        evaluators=evaluators,
    )
    try:
        report = await run_evaluation(
            run_repository=run_repository,
            experiment_repository=SqlAlchemyExperimentRepository(session),
            dataset_repository=SqlAlchemyDatasetRepository(session),
            engine=engine,
            command=CreateEvaluationRunCommand(
                experiment_id=request.experiment_id,
                dataset_id=request.dataset_id,
                metadata=request.metadata,
            ),
        )
    except EvaluationTargetNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except EvaluationTargetMismatchError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return EvaluationRunResponse.from_domain(report.run)


@router.get("/{run_id}", response_model=EvaluationRunResponse)
async def get_evaluation_run_endpoint(
    run_id: int,
    session: SessionDependency,
) -> EvaluationRunResponse:
    run = await SqlAlchemyEvaluationRunRepository(session).get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return EvaluationRunResponse.from_domain(run)


@router.get("/{run_id}/results", response_model=list[EvaluationResultResponse])
async def list_evaluation_results_endpoint(
    run_id: int,
    session: SessionDependency,
) -> list[EvaluationResultResponse]:
    if await SqlAlchemyEvaluationRunRepository(session).get(run_id) is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    results = await SqlAlchemyEvaluationResultRepository(session).list_by_run(run_id)
    return [EvaluationResultResponse.from_domain(result) for result in results]


@router.get("/{run_id}/summary", response_model=list[MetricAggregationResponse])
async def get_evaluation_summary_endpoint(
    run_id: int,
    session: SessionDependency,
) -> list[MetricAggregationResponse]:
    if await SqlAlchemyEvaluationRunRepository(session).get(run_id) is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    results = await SqlAlchemyEvaluationResultRepository(session).list_by_run(run_id)
    return [
        MetricAggregationResponse.from_domain(aggregation)
        for aggregation in aggregate_results(results)
    ]


@router.get(
    "/{candidate_id}/compare/{baseline_id}",
    response_model=list[RegressionDeltaResponse],
)
async def compare_evaluation_runs_endpoint(
    candidate_id: int,
    baseline_id: int,
    session: SessionDependency,
    threshold: Annotated[list[str] | None, Query()] = None,
) -> list[RegressionDeltaResponse]:
    try:
        thresholds = _parse_thresholds(threshold or [])
        evidence = await load_comparison(
            run_repository=SqlAlchemyEvaluationRunRepository(session),
            result_repository=SqlAlchemyEvaluationResultRepository(session),
            experiment_repository=SqlAlchemyExperimentRepository(session),
            baseline_repository=SqlAlchemyBaselineRepository(session),
            candidate_id=candidate_id,
            baseline_id=baseline_id,
        )
        deltas = RegressionDetector(thresholds).detect(
            evidence.baseline_results, evidence.candidate_results
        )
    except ComparisonRunNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ComparisonRunNotCompletedError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (
        ComparisonTargetMismatchError,
        InactiveBaselineError,
        ValueError,
    ) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return [RegressionDeltaResponse.from_domain(delta) for delta in deltas]


def _parse_thresholds(values: list[str]) -> dict[str, float]:
    thresholds: dict[str, float] = {}
    for value in values:
        metric, separator, raw_threshold = value.partition("=")
        if not separator or not metric or metric in thresholds:
            raise ValueError("threshold must use unique non-empty metric=value entries")
        try:
            thresholds[metric] = float(raw_threshold)
        except ValueError as exc:
            raise ValueError("threshold values must be numbers") from exc
    return thresholds


@router.post(
    "/{run_id}/gate",
    response_model=QualityGateResponse,
    response_model_exclude_defaults=True,
)
async def evaluate_quality_gate_endpoint(
    run_id: int,
    policy: QualityGatePolicy,
    session: SessionDependency,
    include_outcome: bool = False,
) -> QualityGateResponse:
    run_repository = SqlAlchemyEvaluationRunRepository(session)
    experiment_repository = SqlAlchemyExperimentRepository(session)
    baseline_repository = SqlAlchemyBaselineRepository(session)
    result_repository = SqlAlchemyEvaluationResultRepository(session)
    run = await run_repository.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    experiment = await experiment_repository.get(run.experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    baseline = await baseline_repository.get_by_project(experiment.project_id)
    if baseline is None:
        raise HTTPException(status_code=422, detail="Project has no active baseline")
    try:
        evidence = await load_comparison(
            run_repository=run_repository,
            result_repository=result_repository,
            experiment_repository=experiment_repository,
            baseline_repository=baseline_repository,
            candidate_id=run_id,
            baseline_id=baseline.evaluation_run_id,
        )
    except ComparisonRunNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ComparisonRunNotCompletedError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (
        ComparisonTargetMismatchError,
        InactiveBaselineError,
    ) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    decision = QualityGate(policy).evaluate_runs(evidence)
    return QualityGateResponse.from_domain(decision, include_outcome=include_outcome)
