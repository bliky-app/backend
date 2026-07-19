from fastapi import APIRouter, Request

from app.modules.authentication.dependencies import (
    CurrentAuthenticationService,
    CurrentOAuth2Form,
)
from app.modules.authentication.exceptions import (
    InvalidCredentialsError,
    InvalidTokenError,
    TokenExpiredError,
)
from app.modules.authentication.schemas import RefreshTokenRequest, TokenResponse
from app.modules.users.exceptions import UserAlreadyExistsError, UserInactiveError
from app.modules.users.schemas import UserCreate
from app.shared.decorators import expected_errors, rate_limit
from app.shared.routing import OpenAPIAwareRoute

router = APIRouter(
    prefix="/authentication",
    tags=["Authentication"],
    route_class=OpenAPIAwareRoute,
)


@router.post(
    "/register",
    response_model=TokenResponse,
)
@rate_limit("5/minute")
@expected_errors(UserAlreadyExistsError)
async def register(
    request: Request,
    user_data: UserCreate,
    service: CurrentAuthenticationService,
) -> TokenResponse:
    return await service.register_new_user(user_data)


@router.post(
    "/login",
    response_model=TokenResponse,
)
@rate_limit("5/minute")
@expected_errors(InvalidCredentialsError, UserInactiveError)
async def login(
    request: Request,
    service: CurrentAuthenticationService,
    form_data: CurrentOAuth2Form,
) -> TokenResponse:
    return await service.authenticate_user(
        email=form_data.username,
        password=form_data.password,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
)
@rate_limit("10/minute")
@expected_errors(
    InvalidTokenError,
    TokenExpiredError,
    InvalidCredentialsError,
    UserInactiveError,
)
async def refresh(
    request: Request,
    service: CurrentAuthenticationService,
    request_data: RefreshTokenRequest,
) -> TokenResponse:
    return await service.refresh_tokens(request_data.refresh_token.get_secret_value())


@router.post(
    "/logout",
    status_code=204,
)
@expected_errors(InvalidTokenError, TokenExpiredError)
async def logout(
    service: CurrentAuthenticationService,
    request_data: RefreshTokenRequest,
) -> None:
    await service.logout(request_data.refresh_token.get_secret_value())
