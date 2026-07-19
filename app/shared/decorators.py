from collections.abc import Callable
from typing import Any, TypeVar, cast

from pydantic import BaseModel

from app.core.setup.exceptions import AppException
from app.core.setup.rate_limiter import limiter

F = TypeVar("F", bound=Callable[..., Any])


class ErrorResponseSchema(BaseModel):
    error: str


def expected_errors(*exceptions: type[AppException]) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        openapi_extra = getattr(func, "openapi_extra", {})
        if "responses" not in openapi_extra:
            openapi_extra["responses"] = {}
        func.openapi_extra = openapi_extra  # type: ignore[attr-defined]

        responses = openapi_extra["responses"]

        for exc_cls in exceptions:
            try:
                exc_instance = exc_cls()  # type: ignore[call-arg]
            except TypeError:
                continue

            status = exc_instance.status_code
            if status not in responses:
                responses[status] = {
                    "description": "Business logic errors",
                    "model": ErrorResponseSchema,
                    "content": {"application/json": {"examples": {}}},
                }

            responses[status]["content"]["application/json"]["examples"][exc_cls.__name__] = {
                "summary": exc_instance.message,
                "value": {"error": exc_instance.message},
            }

        return func

    return decorator


def rate_limit(limit_str: str) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        controlled_func = limiter.limit(limit_str)(func)

        existing_extra = getattr(func, "openapi_extra", {})
        controlled_extra = getattr(controlled_func, "openapi_extra", {})
        controlled_extra.update(existing_extra)

        if "responses" not in controlled_extra:
            controlled_extra["responses"] = {}

        controlled_extra["responses"][429] = {
            "description": "Rate limit exceeded",
            "model": ErrorResponseSchema,
            "content": {
                "application/json": {
                    "examples": {
                        "RateLimitExceeded": {
                            "summary": f"Rate limit exceeded: {limit_str}",
                            "value": {"error": f"Rate limit exceeded: {limit_str}"},
                        }
                    }
                }
            },
        }

        controlled_func.openapi_extra = controlled_extra

        return cast(F, controlled_func)

    return decorator
