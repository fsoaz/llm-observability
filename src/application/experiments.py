"""Experiment use cases."""

from dataclasses import dataclass, field

from src.domain.datasets import JsonValue
from src.domain.experiments import Experiment, ExperimentRepository
from src.domain.projects import ProjectNotFoundError, ProjectRepository


@dataclass(frozen=True, slots=True)
class CreateExperimentCommand:
    """Input for registering an experiment."""

    project_id: int
    name: str
    git_commit: str
    prompt_version: str
    model: str
    configuration: dict[str, JsonValue] = field(default_factory=dict)


async def create_experiment(
    repository: ExperimentRepository,
    project_repository: ProjectRepository,
    command: CreateExperimentCommand,
) -> Experiment:
    """Register an experiment under an existing project."""

    if await project_repository.get(command.project_id) is None:
        raise ProjectNotFoundError(command.project_id)
    return await repository.create(
        project_id=command.project_id,
        name=command.name,
        configuration=command.configuration,
        git_commit=command.git_commit,
        prompt_version=command.prompt_version,
        model=command.model,
    )


async def list_experiments(
    repository: ExperimentRepository,
    project_id: int,
) -> list[Experiment]:
    return await repository.list_by_project(project_id)


async def get_experiment(
    repository: ExperimentRepository,
    experiment_id: int,
) -> Experiment | None:
    return await repository.get(experiment_id)
