from fastapi import APIRouter

from app.modules.authentication.dependencies import CurrentUser
from app.modules.users.schemas import UserResponse
from app.shared.routing import OpenAPIAwareRoute

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    route_class=OpenAPIAwareRoute,
)


@router.get(
    "/me",
    response_model=UserResponse,
)
async def me(user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(user)
