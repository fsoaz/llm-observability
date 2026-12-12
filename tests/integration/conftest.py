"""Disposable PostgreSQL fixtures for integration tests."""

import os
from collections.abc import AsyncIterator
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.infrastructure.persistence.database import get_session
from src.infrastructure.persistence.models import Base
from src.presentation.api.main import app


def validate_test_database_url(value: str) -> None:
    try:
        url = make_url(value)
    except ArgumentError:
        raise ValueError("Invalid TEST_DATABASE_URL") from None
    if (
        url.drivername != "postgresql+asyncpg"
        or not url.database
        or not url.database.endswith("_test")
        or "/" in url.database
        or "database" in url.query
        or "dsn" in url.query
    ):
        raise ValueError(
            "Expected a disposable postgresql+asyncpg database ending in _test"
        )


@pytest.fixture
async def integration_connection() -> AsyncIterator[AsyncConnection]:
    database_url = os.getenv("TEST_DATABASE_URL")
    if database_url is None:
        pytest.skip("TEST_DATABASE_URL is not configured")
    validate_test_database_url(database_url)
    engine = create_async_engine(database_url)
    try:
        async with engine.connect() as connection:
            # A transaction-local schema keeps even pre-existing test tables intact.
            name = await connection.scalar(text("SELECT current_database()"))
            if name != make_url(database_url).database:
                pytest.fail("Connected to an unexpected test database")
            schema = f"test_{uuid4().hex}"
            await connection.execute(text(f"CREATE SCHEMA {schema}"))
            await connection.execute(text(f"SET LOCAL search_path TO {schema}"))
            await connection.run_sync(Base.metadata.create_all)
            yield connection
            # Closing the connection rolls back schema creation and all test data.
    finally:
        await engine.dispose()


@pytest.fixture
def session_factory(
    integration_connection: AsyncConnection,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        integration_connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )


@pytest.fixture
async def integration_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    async with session_factory() as session:
        yield session


@pytest.fixture
async def api_client(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncClient]:
    """Return an API client wired to the disposable test database."""

    async def override_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_session, None)
