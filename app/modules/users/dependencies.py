from typing import Annotated

from fastapi import Depends

from app.modules.users.service import UserService
from app.shared.dependencies import CurrentDatabaseSession


def get_user_service(session: CurrentDatabaseSession) -> UserService:
    return UserService(session)


CurrentUserService = Annotated[UserService, Depends(get_user_service)]
