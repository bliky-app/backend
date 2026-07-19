from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
import pytest

from app.core.settings import settings
from app.modules.authentication.exceptions import InvalidTokenError, TokenExpiredError
from app.modules.authentication.security import (
    decode_token,
    generate_access_token,
    generate_refresh_token,
    get_password_hash,
    verify_password,
)


def test_password_hashing() -> None:
    password = "secret_password"
    hashed = get_password_hash(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_generate_and_decode_access_token() -> None:
    data = {"sub": "123"}
    token = generate_access_token(data)

    assert isinstance(token, str)

    payload = decode_token(token, expected_type="access")
    assert payload["sub"] == "123"
    assert payload["type"] == "access"
    assert "exp" in payload


def test_generate_and_decode_refresh_token() -> None:
    data = {"sub": "123"}
    jti = "test_jti_123"
    token = generate_refresh_token(data, jti=jti)

    assert isinstance(token, str)

    payload = decode_token(token, expected_type="refresh")
    assert payload["sub"] == "123"
    assert payload["type"] == "refresh"
    assert payload["jti"] == jti
    assert "exp" in payload


def test_decode_token_invalid_type() -> None:
    data = {"sub": "123"}
    token = generate_access_token(data)

    with pytest.raises(InvalidTokenError):
        decode_token(token, expected_type="refresh")


def test_decode_token_expired() -> None:
    payload: dict[str, Any] = {"sub": "123", "type": "access"}
    payload["exp"] = int((datetime.now(UTC) - timedelta(minutes=5)).timestamp())

    token = jwt.encode(
        payload,
        settings.secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(TokenExpiredError):
        decode_token(token, expected_type="access")
