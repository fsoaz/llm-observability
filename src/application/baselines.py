"""Baseline promotion use cases."""

from src.domain.baselines import (
    Baseline,
    BaselineRepository,
    BaselineRunNotCompletedError,
    BaselineRunProjectMismatchError,
    EvaluationRunNotFoundForBaselineError,
)
from src.domain.evaluation_runs import EvaluationRunRepository, EvaluationRunStatus
from src.domain.experiments import ExperimentRepository
from src.domain.projects import ProjectNotFoundError, ProjectRepository


async def promote_baseline(
    *,
    baseline_repository: BaselineRepository,
    project_repository: ProjectRepository,
    run_repository: EvaluationRunRepository,
    experiment_repository: ExperimentRepository,
    project_id: int,
    evaluation_run_id: int,
    created_by: str,
) -> Baseline:
    """Replace a project's baseline with one completed evaluation run."""

    if await project_repository.get(project_id) is None:
        raise ProjectNotFoundError(project_id)
    run = await run_repository.get(evaluation_run_id)
    if run is None:
        raise EvaluationRunNotFoundForBaselineError(evaluation_run_id)
    if run.status is not EvaluationRunStatus.COMPLETED:
        raise BaselineRunNotCompletedError(evaluation_run_id, run.status.value)
    experiment = await experiment_repository.get(run.experiment_id)
    if experiment is None or experiment.project_id != project_id:
        raise BaselineRunProjectMismatchError(evaluation_run_id, project_id)
    return await baseline_repository.replace_for_project(
        project_id=project_id,
        evaluation_run_id=evaluation_run_id,
        created_by=created_by,
    )


async def get_baseline(
    *,
    baseline_repository: BaselineRepository,
    project_repository: ProjectRepository,
    project_id: int,
) -> Baseline | None:
    """Return a project's active baseline after validating the project."""

    if await project_repository.get(project_id) is None:
        raise ProjectNotFoundError(project_id)
    return await baseline_repository.get_by_project(project_id)
