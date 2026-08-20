"""Create-and-execute evaluation use case."""

from src.application.evaluation_engine import EvaluationEngine, EvaluationEngineReport
from src.application.evaluation_runs import (
    CreateEvaluationRunCommand,
    create_evaluation_run,
)
from src.domain.datasets import DatasetRepository
from src.domain.evaluation_runs import EvaluationRunRepository
from src.domain.experiments import ExperimentRepository


async def run_evaluation(
    *,
    run_repository: EvaluationRunRepository,
    experiment_repository: ExperimentRepository,
    dataset_repository: DatasetRepository,
    engine: EvaluationEngine,
    command: CreateEvaluationRunCommand,
) -> EvaluationEngineReport:
    """Create a validated pending run and execute it synchronously."""

    run = await create_evaluation_run(
        run_repository,
        experiment_repository,
        dataset_repository,
        command,
    )
    return await engine.execute(run.id)
