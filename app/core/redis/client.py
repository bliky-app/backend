import logging
from collections.abc import AsyncIterator

from redis.asyncio import Redis

from app.core.settings import settings

logger = logging.getLogger(__name__)

redis_client: Redis | None = None


async def init_redis() -> None:
    global redis_client
    redis_client = Redis.from_url(
        settings.redis_url.get_secret_value(),
        encoding="utf-8",
        decode_responses=True,
    )

    try:
        await redis_client.ping()
        logger.info("Redis connection pool initialized")
    except Exception:
        logger.exception("Failed to connect to Redis")
        raise


async def close_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.aclose()
        logger.info("Redis connection pool closed")


async def get_redis_client() -> AsyncIterator[Redis]:
    if redis_client is None:
        raise RuntimeError("Redis client is not initialized")

    try:
        yield redis_client
    except Exception:
        logger.exception("Redis operation error")
        raise
