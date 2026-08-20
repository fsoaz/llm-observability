"""Experiment domain types."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from src.domain.datasets import JsonValue


@dataclass(frozen=True, slots=True)
class Experiment:
    """One reproducible AI application configuration."""

    id: int
    project_id: int
    name: str
    configuration: dict[str, JsonValue]
    git_commit: str
    prompt_version: str
    model: str
    created_at: datetime


class ExperimentRepository(Protocol):
    """Persistence contract for experiments."""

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
        """Persist an experiment."""

    async def list_by_project(self, project_id: int) -> list[Experiment]:
        """Return a project's experiments in creation order."""

    async def get(self, experiment_id: int) -> Experiment | None:
        """Return an experiment by identifier, if present."""
