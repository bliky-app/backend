import uuid

import jwt
import pytest
from httpx import AsyncClient


def _get_random_email() -> str:
    return f"test_{uuid.uuid4()}@example.com"


@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient) -> None:
    payload = {
        "email": _get_random_email(),
        "password": "strongPassword67!",
        "name": "tester",
    }
    response = await client.post("/authentication/register", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "Bearer"

    access_payload = jwt.decode(data["access_token"], options={"verify_signature": False})
    assert access_payload["type"] == "access"
    assert "sub" in access_payload

    refresh_payload = jwt.decode(data["refresh_token"], options={"verify_signature": False})
    assert refresh_payload["type"] == "refresh"
    assert "jti" in refresh_payload
    assert "sub" in refresh_payload


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "password,expected_status",
    [
        ("short1!", 422),
        ("nouppercase1!", 422),
        ("NOLOWER1!", 422),
        ("NoSpecial1", 422),
        ("ValidPass1!", 200),
    ],
)
async def test_register_password_validation(
    client: AsyncClient, password: str, expected_status: int
) -> None:
    payload = {
        "email": _get_random_email(),
        "password": password,
        "name": "tester",
    }
    response = await client.post("/authentication/register", json=payload)
    assert response.status_code == expected_status


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    payload = {
        "email": _get_random_email(),
        "password": "strongPassword67!",
        "name": "tester",
    }
    await client.post("/authentication/register", json=payload)

    response = await client.post("/authentication/register", json=payload)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient) -> None:
    email = _get_random_email()
    payload = {
        "email": email,
        "password": "strongPassword67!",
        "name": "tester",
    }
    await client.post("/authentication/register", json=payload)

    login_data = {"username": email, "password": "strongPassword67!"}
    response = await client.post("/authentication/login", data=login_data)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_invalid_password(client: AsyncClient) -> None:
    email = _get_random_email()
    payload = {
        "email": email,
        "password": "strongPassword67!",
        "name": "tester",
    }
    await client.post("/authentication/register", json=payload)

    login_data = {"username": email, "password": "WrongPassword67!"}
    response = await client.post("/authentication/login", data=login_data)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_email(client: AsyncClient) -> None:
    login_data = {"username": _get_random_email(), "password": "strongPassword67!"}
    response = await client.post("/authentication/login", data=login_data)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_tokens_success(client: AsyncClient) -> None:
    payload = {
        "email": _get_random_email(),
        "password": "strongPassword67!",
        "name": "tester",
    }
    registration_response = await client.post("/authentication/register", json=payload)
    assert registration_response.status_code == 200
    refresh_token = registration_response.json()["refresh_token"]

    refresh_payload = {"refresh_token": refresh_token}
    response = await client.post("/authentication/refresh", json=refresh_payload)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_refresh_invalid_token(client: AsyncClient) -> None:
    refresh_payload = {"refresh_token": "invalid.token.here"}
    response = await client.post("/authentication/refresh", json=refresh_payload)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout_success(client: AsyncClient) -> None:
    payload = {
        "email": _get_random_email(),
        "password": "strongPassword67!",
        "name": "tester",
    }
    registration_response = await client.post("/authentication/register", json=payload)
    assert registration_response.status_code == 200
    refresh_token = registration_response.json()["refresh_token"]

    logout_payload = {"refresh_token": refresh_token}
    logout_response = await client.post("/authentication/logout", json=logout_payload)
    assert logout_response.status_code == 204

    refresh_response = await client.post("/authentication/refresh", json=logout_payload)
    assert refresh_response.status_code == 401


@pytest.mark.asyncio
async def test_double_logout(client: AsyncClient) -> None:
    payload = {
        "email": _get_random_email(),
        "password": "strongPassword67!",
        "name": "tester",
    }
    registration_response = await client.post("/authentication/register", json=payload)
    refresh_token = registration_response.json()["refresh_token"]

    logout_payload = {"refresh_token": refresh_token}
    await client.post("/authentication/logout", json=logout_payload)

    logout_response2 = await client.post("/authentication/logout", json=logout_payload)
    assert logout_response2.status_code == 401
