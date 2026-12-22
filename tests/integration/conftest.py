"""Disposable PostgreSQL fixtures for integration tests."""

import os
from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.models import Base
from src.presentation.api.main import app


def _database_url() -> URL:
    raw = os.getenv("TEST_DATABASE_URL")
    if raw is None:
        pytest.skip("TEST_DATABASE_URL is not configured")
    try:
        url = make_url(raw)
    except (ArgumentError, ValueError):
        pytest.fail("Invalid TEST_DATABASE_URL", pytrace=False)

    if (
        url.drivername != "postgresql+asyncpg"
        or not url.host
        or (url.port is not None and not 1 <= url.port <= 65535)
        or not url.database
        or not url.database.endswith("_test")
        or url.query.keys() & {"database", "dbname", "dsn", "host", "port"}
    ):
        pytest.fail(
            "TEST_DATABASE_URL must target a dedicated test database", pytrace=False
        )
    # Never inherit PGPORT from a different application.
    return url.set(port=5432) if url.port is None else url


async def _drop_tables(connection: AsyncConnection, expected: str) -> None:
    actual = await connection.scalar(text("SELECT current_database()"))
    if actual != expected:
        pytest.fail("Connected database does not match TEST_DATABASE_URL")
    await connection.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def integration_engine() -> AsyncIterator[AsyncEngine]:
    url = _database_url()
    engine = create_async_engine(url)
    try:
        async with engine.begin() as connection:
            await _drop_tables(connection, url.database)
            await connection.run_sync(Base.metadata.create_all)

        yield engine

        async with engine.begin() as connection:
            await _drop_tables(connection, url.database)
    finally:
        await engine.dispose()


@pytest.fixture
async def integration_session(
    integration_engine: AsyncEngine,
) -> AsyncIterator[AsyncSession]:
    factory = async_sessionmaker(integration_engine, expire_on_commit=False)
    async with factory() as session:
        yield session


@pytest.fixture
async def api_client(integration_engine: AsyncEngine) -> AsyncIterator[AsyncClient]:
    """Return an API client wired to the disposable test database."""

    factory = async_sessionmaker(integration_engine, expire_on_commit=False)

    async def override_session() -> AsyncIterator[AsyncSession]:
        async with factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
