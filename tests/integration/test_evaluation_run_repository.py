"""PostgreSQL evaluation-run persistence tests."""

from datetime import UTC, datetime

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.evaluation_runs import EvaluationRunStatus
from src.infrastructure.persistence.dataset_repository import (
    SqlAlchemyDatasetRepository,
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


@pytest.mark.asyncio
async def test_repository_persists_run_lifecycle(
    integration_session: AsyncSession,
) -> None:
    project = await SqlAlchemyProjectRepository(integration_session).create(
        name="App", slug="app", description=None
    )
    dataset = await SqlAlchemyDatasetRepository(integration_session).create(
        project_id=project.id, name="Data", version="v1", description=None, metadata={}
    )
    experiment = await SqlAlchemyExperimentRepository(integration_session).create(
        project_id=project.id,
        name="Baseline",
        configuration={},
        git_commit="abc",
        prompt_version="v1",
        model="model",
    )
    repository = SqlAlchemyEvaluationRunRepository(integration_session)
    pending = await repository.create(
        experiment_id=experiment.id, dataset_id=dataset.id, metadata={"source": "test"}
    )
    running = await repository.save(pending.start(datetime.now(UTC)))
    completed = await repository.save(
        running.complete(successful_cases=9, failed_cases=1, at=datetime.now(UTC))
    )
    loaded = await repository.get(completed.id)

    assert loaded == completed
    assert loaded is not None
    assert loaded.status is EvaluationRunStatus.COMPLETED
    assert loaded.total_cases == 10
