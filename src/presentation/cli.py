"""CI-compatible command-line client for the evaluation API."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn, Protocol

import httpx

from src.application.quality_gate import load_quality_gate_policy


class CliUsageError(ValueError):
    """Raised for malformed CLI arguments without terminating unit tests."""


class CliParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise CliUsageError(message)


class EvaluationClient(Protocol):
    def run(
        self,
        *,
        project_id: int,
        dataset_id: int,
        experiment_id: int,
    ) -> object: ...

    def compare(
        self,
        *,
        candidate_id: int,
        baseline_id: int,
        thresholds: list[str],
    ) -> object: ...

    def gate(self, *, run_id: int, policy: dict[str, object]) -> dict[str, object]: ...


class HttpEvaluationClient:
    """Synchronous HTTP client used by the console entrypoint."""

    def __init__(self, base_url: str, *, api_key: str | None = None) -> None:
        if not base_url.strip():
            raise ValueError("LLMEVAL_API_URL must not be empty")
        self.base_url = base_url.rstrip("/")
        self.headers = {"X-API-Key": api_key} if api_key else {}

    def run(
        self,
        *,
        project_id: int,
        dataset_id: int,
        experiment_id: int,
    ) -> object:
        with httpx.Client(base_url=self.base_url, headers=self.headers) as client:
            experiment = self._json_object(
                client.get(f"/experiments/{experiment_id}")
            )
            dataset = self._json_object(client.get(f"/datasets/{dataset_id}"))
            if experiment.get("project_id") != project_id:
                raise ValueError("experiment does not belong to --project")
            if dataset.get("project_id") != project_id:
                raise ValueError("dataset does not belong to --project")
            return self._json_object(
                client.post(
                    "/evaluation-runs",
                    json={
                        "experiment_id": experiment_id,
                        "dataset_id": dataset_id,
                        "metadata": {"trigger": "cli"},
                    },
                )
            )

    def compare(
        self,
        *,
        candidate_id: int,
        baseline_id: int,
        thresholds: list[str],
    ) -> object:
        with httpx.Client(base_url=self.base_url, headers=self.headers) as client:
            response = client.get(
                f"/evaluation-runs/{candidate_id}/compare/{baseline_id}",
                params=[("threshold", value) for value in thresholds],
            )
            return self._json_value(response)

    def gate(self, *, run_id: int, policy: dict[str, object]) -> dict[str, object]:
        with httpx.Client(base_url=self.base_url, headers=self.headers) as client:
            value = self._json_object(
                client.post(f"/evaluation-runs/{run_id}/gate", json=policy)
            )
        if not isinstance(value, dict) or not isinstance(value.get("passed"), bool):
            raise ValueError("gate response does not contain a Boolean passed field")
        return value

    @staticmethod
    def _json_value(response: httpx.Response) -> object:
        response.raise_for_status()
        return response.json()

    @classmethod
    def _json_object(cls, response: httpx.Response) -> dict[str, object]:
        value = cls._json_value(response)
        if not isinstance(value, dict):
            raise ValueError("API response must be a JSON object")
        return value


def build_parser() -> CliParser:
    parser = CliParser(prog="llmeval")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--project", type=int, required=True)
    run_parser.add_argument("--dataset", type=int, required=True)
    run_parser.add_argument("--experiment", type=int, required=True)

    compare_parser = subparsers.add_parser("compare")
    compare_parser.add_argument("--candidate", type=int, required=True)
    compare_parser.add_argument("--baseline", type=int, required=True)
    compare_parser.add_argument("--threshold", action="append", default=[])

    gate_parser = subparsers.add_parser("gate")
    gate_parser.add_argument("run_id", type=int)
    gate_parser.add_argument("--policy", type=Path, default=Path("quality-gate.yaml"))
    return parser


def run_cli(
    argv: Sequence[str] | None = None,
    *,
    client: EvaluationClient | None = None,
) -> int:
    """Execute one command and return its stable process exit code."""

    try:
        arguments = build_parser().parse_args(argv)
        api_client = client or HttpEvaluationClient(
            os.getenv("LLMEVAL_API_URL", "http://localhost:8000"),
            api_key=os.getenv("LLMEVAL_API_KEY"),
        )
        if arguments.command == "run":
            output = api_client.run(
                project_id=arguments.project,
                dataset_id=arguments.dataset,
                experiment_id=arguments.experiment,
            )
            exit_code = 0
        elif arguments.command == "compare":
            output = api_client.compare(
                candidate_id=arguments.candidate,
                baseline_id=arguments.baseline,
                thresholds=arguments.threshold,
            )
            exit_code = 0
        else:
            policy = load_quality_gate_policy(arguments.policy)
            output = api_client.gate(
                run_id=arguments.run_id,
                policy=policy.model_dump(by_alias=True),
            )
            exit_code = 0 if output["passed"] else 1
        print(json.dumps(output, indent=2, sort_keys=True))
        return exit_code
    except (CliUsageError, httpx.HTTPError, OSError, ValueError) as exc:
        print(f"llmeval: {exc}", file=sys.stderr)
        return 2


def main() -> NoReturn:
    raise SystemExit(run_cli())
