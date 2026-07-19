from collections.abc import AsyncGenerator, Generator
from typing import cast

import fakeredis.aioredis
import pytest
import pytest_asyncio
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.database.session import get_session
from app.core.redis.client import get_redis_client
from app.core.settings import settings
from app.core.setup.rate_limiter import limiter
from app.main import app as _app


@pytest_asyncio.fixture()
async def database_session() -> AsyncGenerator[AsyncSession, None]:
    test_engine = create_async_engine(
        settings.database_url.get_secret_value(),
        poolclass=NullPool,
    )

    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        async with AsyncSession(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        ) as session:
            yield session

        await transaction.rollback()

    await test_engine.dispose()


@pytest_asyncio.fixture()
async def mock_redis() -> AsyncGenerator[Redis, None]:
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    yield cast(Redis, redis)
    await redis.aclose()


@pytest.fixture()
def app(database_session: AsyncSession, mock_redis: Redis) -> Generator[FastAPI, None, None]:
    original_limiter_enabled = limiter.enabled
    limiter.enabled = False

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        yield database_session

    _app.dependency_overrides[get_session] = override_get_session

    async def override_get_redis() -> AsyncGenerator[Redis, None]:
        yield mock_redis

    _app.dependency_overrides[get_redis_client] = override_get_redis

    yield _app

    _app.dependency_overrides.clear()
    limiter.enabled = original_limiter_enabled


@pytest_asyncio.fixture()
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test/api/v1"
    ) as async_client:
        yield async_client
