"""Exercise fixture safeguards without opening a database connection."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from tests.integration import conftest as fixtures


@pytest.mark.parametrize(
    "url",
    [
        "",
        "invalid",
        "postgresql://localhost/app_test",
        "postgresql+asyncpg://localhost",
        "postgresql+asyncpg:///app_test",
        "postgresql+asyncpg://localhost/app_test_backup",
        "postgresql+asyncpg://localhost/app?application_name=ci_test",
        "postgresql+asyncpg://localhost/app_test?database=app",
        "postgresql+asyncpg://localhost/app_test?%64atabase=app",
        "postgresql+asyncpg://localhost/app_test?dsn=postgresql://other/app",
        "postgresql+asyncpg://localhost/app_test?host=other",
        "postgresql+asyncpg://localhost/app_test?port=5433",
        "postgresql+asyncpg://localhost/app_test?dbname=app",
        "postgresql+asyncpg://localhost:invalid/app_test",
        "postgresql+asyncpg://localhost:0/app_test",
        "postgresql+asyncpg://localhost:65536/app_test",
    ],
)
async def test_unsafe_url_never_creates_engine(monkeypatch, url):
    monkeypatch.setenv("TEST_DATABASE_URL", url)
    factory = MagicMock()
    monkeypatch.setattr(fixtures, "create_async_engine", factory)
    with pytest.raises(pytest.fail.Exception, match="TEST_DATABASE_URL"):
        await anext(fixtures.integration_engine.__wrapped__())
    factory.assert_not_called()


def test_default_port_is_independent_of_environment(monkeypatch):
    monkeypatch.setenv("PGPORT", "9999")
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+asyncpg://localhost/app_test")
    assert fixtures._database_url().port == 5432


def test_unconfigured_database_skips(monkeypatch):
    monkeypatch.delenv("TEST_DATABASE_URL", raising=False)
    with pytest.raises(pytest.skip.Exception):
        fixtures._database_url()


@pytest.mark.parametrize("mismatch", ["setup", "teardown", None])
async def test_each_drop_checks_its_own_connection(monkeypatch, mismatch):
    monkeypatch.setenv(
        "TEST_DATABASE_URL", "postgresql+asyncpg://localhost/app_test?ssl=disable"
    )
    engine = MagicMock()
    engine.dispose = AsyncMock()
    monkeypatch.setattr(fixtures, "create_async_engine", lambda url: engine)
    setup, teardown = AsyncMock(), AsyncMock()
    transactions = []
    for phase, connection in [("setup", setup), ("teardown", teardown)]:
        connection.scalar.return_value = (
            "other_test" if mismatch == phase else "app_test"
        )
        transaction = MagicMock()
        transaction.__aenter__.return_value = connection
        transactions.append(transaction)
    engine.begin.side_effect = transactions
    fixture = fixtures.integration_engine.__wrapped__()
    if mismatch == "setup":
        with pytest.raises(pytest.fail.Exception, match="Connected database"):
            await anext(fixture)
        setup.run_sync.assert_not_awaited()
        teardown.scalar.assert_not_awaited()
    else:
        assert await anext(fixture) is engine
        assert setup.run_sync.await_count == 2
        if mismatch == "teardown":
            with pytest.raises(pytest.fail.Exception, match="Connected database"):
                await anext(fixture)
            teardown.run_sync.assert_not_awaited()
        else:
            with pytest.raises(StopAsyncIteration):
                await anext(fixture)
            teardown.run_sync.assert_awaited_once_with(fixtures.Base.metadata.drop_all)
        teardown.scalar.assert_awaited_once()
    setup.scalar.assert_awaited_once()
    engine.dispose.assert_awaited_once()
