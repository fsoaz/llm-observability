"""FastAPI application entrypoint."""

from fastapi import FastAPI

from src.application.evaluation_engine import ApplicationRunner
from src.domain.evaluators import Evaluator
from src.presentation.api.routers.baselines import router as baselines_router
from src.presentation.api.routers.datasets import router as datasets_router
from src.presentation.api.routers.evaluation_runs import (
    router as evaluation_runs_router,
)
from src.presentation.api.routers.experiments import router as experiments_router
from src.presentation.api.routers.health import router as health_router
from src.presentation.api.routers.projects import router as projects_router
from src.presentation.api.routers.test_cases import router as test_cases_router


def create_app(
    *,
    application_runner: ApplicationRunner | None = None,
    evaluators: list[Evaluator] | None = None,
) -> FastAPI:
    """Create and configure the API application."""

    application = FastAPI(title="LLM Observability", version="0.1.0")
    application.include_router(health_router)
    application.include_router(baselines_router)
    application.include_router(projects_router)
    application.include_router(datasets_router)
    application.include_router(test_cases_router)
    application.include_router(experiments_router)
    application.include_router(evaluation_runs_router)
    if application_runner is not None:
        application.state.application_runner = application_runner
    if evaluators is not None:
        application.state.evaluators = list(evaluators)
    return application


app = create_app()
