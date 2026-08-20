"""Evaluation-run use cases."""

from dataclasses import dataclass, field
from datetime import datetime

from src.domain.datasets import DatasetRepository, JsonValue
from src.domain.evaluation_runs import EvaluationRun, EvaluationRunRepository
from src.domain.experiments import ExperimentRepository


class EvaluationTargetNotFoundError(ValueError):
    """Raised when the selected dataset or experiment is missing."""


class EvaluationTargetMismatchError(ValueError):
    """Raised when dataset and experiment belong to different projects."""


class EvaluationRunNotFoundError(ValueError):
    """Raised when a requested evaluation run is missing."""


@dataclass(frozen=True, slots=True)
class CreateEvaluationRunCommand:
    experiment_id: int
    dataset_id: int
    metadata: dict[str, JsonValue] = field(default_factory=dict)


async def create_evaluation_run(
    repository: EvaluationRunRepository,
    experiment_repository: ExperimentRepository,
    dataset_repository: DatasetRepository,
    command: CreateEvaluationRunCommand,
) -> EvaluationRun:
    experiment = await experiment_repository.get(command.experiment_id)
    dataset = await dataset_repository.get(command.dataset_id)
    if experiment is None or dataset is None:
        raise EvaluationTargetNotFoundError("Dataset or experiment not found")
    if experiment.project_id != dataset.project_id:
        raise EvaluationTargetMismatchError(
            "Dataset and experiment must belong to the same project"
        )
    return await repository.create(
        experiment_id=command.experiment_id,
        dataset_id=command.dataset_id,
        metadata=command.metadata,
    )


async def start_evaluation_run(
    repository: EvaluationRunRepository,
    run_id: int,
    at: datetime,
) -> EvaluationRun:
    run = await _get_run(repository, run_id)
    return await repository.save(run.start(at))


async def _get_run(
    repository: EvaluationRunRepository,
    run_id: int,
) -> EvaluationRun:
    run = await repository.get(run_id)
    if run is None:
        raise EvaluationRunNotFoundError(f"Evaluation run {run_id} not found")
    return run
