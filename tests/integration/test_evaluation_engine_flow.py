"""PostgreSQL-backed evaluation-engine integration test."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.evaluation_engine import ApplicationExecution, EvaluationEngine
from src.domain.evaluation_runs import EvaluationRunStatus
from src.domain.test_cases import NewTestCase
from src.domain.test_cases import TestCase as DomainTestCase
from src.infrastructure.evaluators.mrr import MRREvaluator
from src.infrastructure.evaluators.retrieval_recall import RetrievalRecallEvaluator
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
from src.infrastructure.persistence.project_repository import (
    SqlAlchemyProjectRepository,
)
from src.infrastructure.persistence.test_case_repository import (
    SqlAlchemyTestCaseRepository,
)


class IntegrationRunner:
    async def execute(self, test_case: DomainTestCase) -> ApplicationExecution:
        return ApplicationExecution(
            actual_output="Grounded answer",
            retrieved_context_ids=["other", "expected"],
            retrieved_contexts=["Other context", "Expected context"],
            metadata={"total_ms": 25.0},
        )


@pytest.mark.asyncio
async def test_engine_runs_real_evaluators_and_persists_results(
    integration_session: AsyncSession,
) -> None:
    project = await SqlAlchemyProjectRepository(integration_session).create(
        name="App", slug="engine-app", description=None
    )
    dataset = await SqlAlchemyDatasetRepository(integration_session).create(
        project_id=project.id,
        name="Regression",
        version="v1",
        description=None,
        metadata={},
    )
    experiment = await SqlAlchemyExperimentRepository(integration_session).create(
        project_id=project.id,
        name="Baseline",
        configuration={},
        git_commit="abc123",
        prompt_version="v1",
        model="model",
    )
    cases = await SqlAlchemyTestCaseRepository(integration_session).bulk_create(
        dataset.id,
        [
            NewTestCase(
                input="Question",
                expected_output="Expected answer",
                expected_context_ids=["expected"],
                tags=["integration"],
            )
        ],
    )
    run_repository = SqlAlchemyEvaluationRunRepository(integration_session)
    run = await run_repository.create(
        experiment_id=experiment.id,
        dataset_id=dataset.id,
        metadata={"source": "integration"},
    )
    result_repository = SqlAlchemyEvaluationResultRepository(integration_session)
    engine = EvaluationEngine(
        run_repository=run_repository,
        test_case_repository=SqlAlchemyTestCaseRepository(integration_session),
        result_repository=result_repository,
        runner=IntegrationRunner(),
        evaluators=[RetrievalRecallEvaluator(3), MRREvaluator()],
    )

    report = await engine.execute(run.id)
    persisted = await result_repository.list_by_run(run.id)

    assert report.run.status is EvaluationRunStatus.COMPLETED
    assert report.run.total_cases == 1
    assert report.run.successful_cases == 1
    assert report.failures == []
    assert [result.metric_name for result in persisted] == ["recall_at_3", "mrr"]
    assert [result.score for result in persisted] == [1.0, 0.5]
    assert all(result.evaluation_run_id == run.id for result in persisted)
    assert all(result.test_case_id == cases[0].id for result in persisted)
