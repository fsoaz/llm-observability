"""Reject unsafe database targets before creating an engine."""

import pytest
from conftest import validate_test_database_url


@pytest.mark.parametrize(
    "target",
    [
        "postgresql+asyncpg://localhost/dev_test_copy",
        "postgresql+asyncpg://localhost/dev?application_name=client_test",
        "postgresql+asyncpg://localhost/dev_test?database=dev",
        "postgresql+asyncpg://localhost/dev_test?dsn=other",
        "postgresql://localhost/dev_test",
        "invalid",
    ],
)
def test_rejects_unsafe_test_database(target: str) -> None:
    with pytest.raises(ValueError):
        validate_test_database_url(target)


def test_accepts_dedicated_database_with_parameters() -> None:
    validate_test_database_url("postgresql+asyncpg://localhost/db_test?ssl=disable")
