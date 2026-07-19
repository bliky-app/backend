from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.modules.authentication.exceptions import InvalidTokenError
from app.modules.authentication.redis_repository import (
    AuthenticationRedisRepository,
)
from app.modules.authentication.security import decode_token
from app.modules.authentication.service import AuthenticationService
from app.modules.users.dependencies import CurrentUserService
from app.modules.users.exceptions import UserInactiveError, UserNotFoundError
from app.modules.users.models import User
from app.shared.dependencies import CurrentDatabaseSession, CurrentRedisSession


def get_authentication_service(
    session: CurrentDatabaseSession,
    redis: CurrentRedisSession,
) -> AuthenticationService:
    redis_repo = AuthenticationRedisRepository(redis)
    return AuthenticationService(session, redis_repo)


CurrentAuthenticationService = Annotated[AuthenticationService, Depends(get_authentication_service)]

CurrentOAuth2Form = Annotated[OAuth2PasswordRequestForm, Depends()]


async def get_current_user(
    token: Annotated[
        str,
        Depends(OAuth2PasswordBearer(tokenUrl="/api/v1/authentication/login")),
    ],
    user_service: CurrentUserService,
) -> User:
    payload = decode_token(token, expected_type="access")

    raw_user_id: str | None = payload.get("sub")
    if raw_user_id is None or not raw_user_id.isdigit():
        raise InvalidTokenError()

    user_id = int(raw_user_id)

    user: User | None = await user_service.get_user_by_id(user_id)
    if user is None:
        raise UserNotFoundError()

    if not user.is_active:
        raise UserInactiveError()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
