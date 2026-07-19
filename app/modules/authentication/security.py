from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.settings import settings
from app.modules.authentication.exceptions import (
    InvalidTokenError,
    TokenExpiredError,
    WeakPasswordError,
)

_PASSWORD_HASH = PasswordHash.recommended()


def get_password_hash(password: str) -> str:
    return _PASSWORD_HASH.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return _PASSWORD_HASH.verify(plain, hashed)


def _generate_token(data: dict[str, Any], token_type: str, expires_delta: timedelta) -> str:
    to_encode = data.copy()
    to_encode.update({"type": token_type, "exp": datetime.now(UTC) + expires_delta})

    return jwt.encode(
        to_encode,
        settings.secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def generate_access_token(data: dict[str, Any]) -> str:
    return _generate_token(
        data,
        "access",
        timedelta(minutes=settings.access_token_expire_minutes),
    )


def generate_refresh_token(data: dict[str, Any], jti: str) -> str:
    payload = data.copy()
    payload["jti"] = jti
    return _generate_token(
        payload,
        "refresh",
        timedelta(days=settings.refresh_token_expire_days),
    )


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
        )
        token_type = payload.get("type")

        if token_type != expected_type:
            raise InvalidTokenError()

        return payload

    except jwt.ExpiredSignatureError:
        raise TokenExpiredError() from None
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise InvalidTokenError() from exc


def validate_password_complexity(password: str) -> None:
    if len(password) < 8:
        raise WeakPasswordError("password_too_short")
    if not any(char.isdigit() for char in password):
        raise WeakPasswordError("password_requires_digit")
    if not any(char.islower() for char in password):
        raise WeakPasswordError("password_requires_lowercase")
    if not any(char.isupper() for char in password):
        raise WeakPasswordError("password_requires_uppercase")
    if not any(not char.isalnum() for char in password):
        raise WeakPasswordError("password_requires_special_character")


def extract_user_id_from_payload(payload: dict[str, Any]) -> int:
    raw = payload.get("sub")
    if raw is None or not raw.isdigit():
        raise InvalidTokenError()
    return int(raw)
