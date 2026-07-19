from fastapi import APIRouter

from app.modules.authentication.router import router as authentication_router
from app.modules.authorization.router import router as authorization_router
from app.modules.users.router import router as users_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(authentication_router)
api_router.include_router(authorization_router)
api_router.include_router(users_router)
