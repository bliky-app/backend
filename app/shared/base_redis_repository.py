from datetime import timedelta

from redis.asyncio import Redis


class BaseRedisRepository:
    def __init__(self, redis: Redis, prefix: str):
        self.redis = redis
        self.prefix = prefix

    def _get_key(self, identifier: str | int) -> str:
        return f"{self.prefix}:{identifier}"

    async def set_with_expiration(
        self,
        identifier: str | int,
        expires_in: timedelta,
        value: str = "1",
    ) -> None:
        await self.redis.set(
            self._get_key(identifier),
            value,
            ex=expires_in,
        )

    async def get(self, identifier: str | int) -> str | None:
        key = self._get_key(identifier)
        value = await self.redis.get(key)

        if value is None:
            return None
        if isinstance(value, bytes):
            return value.decode("utf-8")
        return str(value)

    async def exists(self, identifier: str | int) -> bool:
        return await self.redis.exists(self._get_key(identifier)) > 0

    async def delete(self, identifier: str | int) -> None:
        await self.redis.delete(self._get_key(identifier))
