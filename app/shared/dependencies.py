from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database.session import get_session
from app.core.redis.client import get_redis_client

CurrentDatabaseSession = Annotated[AsyncSession, Depends(get_session)]
CurrentRedisSession = Annotated[Redis, Depends(get_redis_client)]
