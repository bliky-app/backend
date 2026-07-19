from datetime import timedelta

from redis.asyncio import Redis

from app.shared.base_redis_repository import BaseRedisRepository


class AuthenticationRedisRepository(BaseRedisRepository):
    def __init__(self, redis: Redis):
        super().__init__(redis, prefix="authentication:refresh")

    async def save_session(self, user_id: int, jti: str, expires_in: timedelta) -> None:
        await self.set_with_expiration(f"{user_id}:{jti}", expires_in, value="active")

    async def check_session(self, user_id: int, jti: str) -> bool:
        return await self.exists(f"{user_id}:{jti}")

    async def revoke_session(self, user_id: int, jti: str) -> None:
        await self.delete(f"{user_id}:{jti}")
