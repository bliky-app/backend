import uuid
from datetime import timedelta

from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import settings
from app.modules.authentication.exceptions import InvalidCredentialsError, InvalidTokenError
from app.modules.authentication.redis_repository import AuthenticationRedisRepository
from app.modules.authentication.schemas import TokenResponse
from app.modules.authentication.security import (
    decode_token,
    extract_user_id_from_payload,
    generate_access_token,
    generate_refresh_token,
    get_password_hash,
    validate_password_complexity,
    verify_password,
)
from app.modules.users.exceptions import UserInactiveError
from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService


class AuthenticationService:
    def __init__(self, session: AsyncSession, redis_repo: AuthenticationRedisRepository):
        self.session = session
        self.user_service = UserService(session)
        self.redis_repo = redis_repo

    async def _generate_tokens_for_user(self, user_id: int) -> TokenResponse:
        payload = {"sub": str(user_id)}
        jti = str(uuid.uuid4())

        access_token = generate_access_token(payload)
        refresh_token = generate_refresh_token(payload, jti=jti)

        await self.redis_repo.save_session(
            user_id=user_id,
            jti=jti,
            expires_in=timedelta(days=settings.refresh_token_expire_days),
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    async def register_new_user(self, user_in: UserCreate) -> TokenResponse:
        validate_password_complexity(user_in.password.get_secret_value())
        hashed_password = await run_in_threadpool(
            get_password_hash,
            user_in.password.get_secret_value()
        )
        new_user = await self.user_service.create_user(user_in, hashed_password)

        return await self._generate_tokens_for_user(new_user.id)

    async def authenticate_user(self, email: str, password: str) -> TokenResponse:
        user = await self.user_service.get_user_by_email(email)
        if user is None:
            raise InvalidCredentialsError()

        is_valid = await run_in_threadpool(verify_password, password, user.hashed_password)
        if not is_valid:
            raise InvalidCredentialsError()

        if not user.is_active:
            raise UserInactiveError()

        return await self._generate_tokens_for_user(user.id)

    async def refresh_tokens(self, refresh_token: str) -> TokenResponse:
        payload = decode_token(refresh_token, expected_type="refresh")

        jti: str | None = payload.get("jti")
        if jti is None:
            raise InvalidTokenError()

        user_id = extract_user_id_from_payload(payload)

        is_valid_session = await self.redis_repo.check_session(user_id, jti)
        if not is_valid_session:
            raise InvalidCredentialsError()

        user = await self.user_service.get_user_by_id(user_id)
        if user is None:
            raise InvalidCredentialsError()

        if not user.is_active:
            raise UserInactiveError()

        await self.redis_repo.revoke_session(user_id, jti)

        return await self._generate_tokens_for_user(user.id)

    async def logout(self, refresh_token: str) -> None:
        payload = decode_token(refresh_token, expected_type="refresh")

        jti: str | None = payload.get("jti")
        if jti is None:
            raise InvalidTokenError()

        user_id = extract_user_id_from_payload(payload)

        is_valid_session = await self.redis_repo.check_session(user_id, jti)
        if not is_valid_session:
            raise InvalidTokenError()

        await self.redis_repo.revoke_session(user_id, jti)
