"""CLI parsing, delegation, and exit-code tests."""

from typing import Any

import pytest

from src.presentation.cli import run_cli


class StubClient:
    def __init__(
        self,
        *,
        gate_passed: bool = True,
        error: Exception | None = None,
    ) -> None:
        self.gate_passed = gate_passed
        self.error = error
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def run(self, **arguments: int) -> object:
        self.calls.append(("run", arguments))
        return {"id": 10, "status": "completed"}

    def compare(self, **arguments: object) -> object:
        self.calls.append(("compare", arguments))
        return {"comparison": []}

    def gate(self, **arguments: object) -> dict[str, object]:
        if self.error is not None:
            raise self.error
        self.calls.append(("gate", arguments))
        return {"passed": self.gate_passed, "violations": []}


def test_run_parses_identifiers_and_delegates(capsys: object) -> None:
    client = StubClient()

    exit_code = run_cli(
        ["run", "--project", "1", "--dataset", "2", "--experiment", "3"],
        client=client,
    )

    assert exit_code == 0
    assert client.calls == [
        ("run", {"project_id": 1, "dataset_id": 2, "experiment_id": 3})
    ]


def test_compare_parses_thresholds() -> None:
    client = StubClient()

    exit_code = run_cli(
        [
            "compare",
            "--candidate",
            "5",
            "--baseline",
            "4",
            "--threshold",
            "mrr=0.02",
        ],
        client=client,
    )

    assert exit_code == 0
    assert client.calls == [
        (
            "compare",
            {
                "candidate_id": 5,
                "baseline_id": 4,
                "thresholds": ["mrr=0.02"],
            },
        )
    ]


def test_gate_returns_zero_for_pass(tmp_path: object) -> None:
    from pathlib import Path

    policy = Path(str(tmp_path)) / "gate.yaml"
    policy.write_text("required: {}\n", encoding="utf-8")

    assert run_cli(["gate", "9", "--policy", str(policy)], client=StubClient()) == 0


def test_gate_returns_one_for_failure(tmp_path: object) -> None:
    from pathlib import Path

    policy = Path(str(tmp_path)) / "gate.json"
    policy.write_text('{"required": {}}', encoding="utf-8")

    assert (
        run_cli(
            ["gate", "9", "--policy", str(policy)],
            client=StubClient(gate_passed=False),
        )
        == 1
    )


def test_malformed_invocation_returns_two() -> None:
    assert run_cli(["gate"], client=StubClient()) == 2


def test_configuration_or_client_failure_returns_two(tmp_path: object) -> None:
    from pathlib import Path

    policy = Path(str(tmp_path)) / "gate.yaml"
    policy.write_text("required: {}\n", encoding="utf-8")
    client = StubClient(error=ValueError("bad configuration"))

    assert run_cli(["gate", "9", "--policy", str(policy)], client=client) == 2


@pytest.mark.parametrize(
    "document",
    ["limits: {attack_success_rate: {max: yes}}", "required: [", '{"limits":'],
)
def test_invalid_policy_stops_before_api_request(tmp_path, capsys, document):
    policy = tmp_path / "gate.yaml"
    policy.write_text(document, encoding="utf-8")
    client = StubClient()
    assert run_cli(["gate", "9", "--policy", str(policy)], client=client) == 2
    assert client.calls == []
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err.startswith("llmeval:")
    assert "Traceback" not in output.err
