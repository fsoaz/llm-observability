"""Experiment use-case tests."""

from datetime import UTC, datetime

import pytest

from src.application.experiments import CreateExperimentCommand, create_experiment
from src.domain.datasets import JsonValue
from src.domain.experiments import Experiment
from src.domain.projects import Project, ProjectNotFoundError


class FakeExperimentRepository:
    async def create(
        self,
        *,
        project_id: int,
        name: str,
        configuration: dict[str, JsonValue],
        git_commit: str,
        prompt_version: str,
        model: str,
    ) -> Experiment:
        return Experiment(
            1,
            project_id,
            name,
            configuration,
            git_commit,
            prompt_version,
            model,
            datetime.now(UTC),
        )

    async def list_by_project(self, project_id: int) -> list[Experiment]:
        return []

    async def get(self, experiment_id: int) -> Experiment | None:
        return None


class FakeProjectRepository:
    def __init__(self, exists: bool) -> None:
        self.exists = exists

    async def create(self, **kwargs: object) -> Project:
        raise AssertionError("not used")

    async def list(self) -> list[Project]:
        return []

    async def get(self, project_id: int) -> Project | None:
        if not self.exists:
            return None
        now = datetime.now(UTC)
        return Project(project_id, "App", "app", None, now, now)


@pytest.mark.asyncio
async def test_create_experiment_preserves_arbitrary_configuration() -> None:
    configuration: dict[str, JsonValue] = {
        "retrieval": {"top_k": 20, "reranker": True},
        "generation": {"temperature": 0.2},
    }
    experiment = await create_experiment(
        FakeExperimentRepository(),
        FakeProjectRepository(True),
        CreateExperimentCommand(
            1, "Reranker", "abc123", "prompt-v2", "gpt-5", configuration
        ),
    )
    assert experiment.configuration == configuration


@pytest.mark.asyncio
async def test_create_experiment_rejects_missing_project() -> None:
    with pytest.raises(ProjectNotFoundError, match="Project 9 not found"):
        await create_experiment(
            FakeExperimentRepository(),
            FakeProjectRepository(False),
            CreateExperimentCommand(9, "Baseline", "abc", "v1", "model"),
        )
