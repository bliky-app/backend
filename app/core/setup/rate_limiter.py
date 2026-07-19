from fastapi import FastAPI
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.settings import settings

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.redis_url.get_secret_value(),
)


def setup_rate_limiter(app: FastAPI) -> None:
    app.state.limiter = limiter
