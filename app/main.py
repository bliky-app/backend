from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from granian.constants import Interfaces
from granian.server import Server

from app.api.v1.router import api_router as api_v1_router
from app.core.database.session import async_engine
from app.core.redis.client import close_redis, init_redis
from app.core.settings import settings
from app.core.setup.exceptions import setup_exception_handlers
from app.core.setup.metrics import setup_metrics
from app.core.setup.middlewares import setup_middlewares
from app.core.setup.rate_limiter import setup_rate_limiter


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_redis()
    yield
    await close_redis()
    await async_engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="bliky API", lifespan=lifespan)

    setup_rate_limiter(app)
    setup_middlewares(app)
    setup_exception_handlers(app)
    setup_metrics(app)

    app.include_router(api_v1_router)

    return app


app = create_app()

if __name__ == "__main__":
    server = Server(
        "app.main:app",
        address=settings.address,
        port=settings.port,
        reload=settings.debug,
        workers=settings.workers_count,
        interface=Interfaces.ASGI,
    )
    server.serve()
