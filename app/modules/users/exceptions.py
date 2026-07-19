from app.core.setup.exceptions import AppException


class UserAlreadyExistsError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=400, message="user_already_exists")


class UserNotFoundError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=404, message="user_not_found")


class UserInactiveError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=403, message="user_inactive")
