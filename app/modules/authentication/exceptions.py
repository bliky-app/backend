from app.core.setup.exceptions import AppException


class InvalidCredentialsError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=401, message="invalid_email_or_password")


class InvalidTokenError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=401, message="invalid_token")


class TokenExpiredError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=401, message="token_expired")


class WeakPasswordError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(status_code=422, message=message)
