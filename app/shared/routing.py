from collections.abc import Callable
from typing import Any

from fastapi.routing import APIRoute

from app.modules.authentication.dependencies import get_current_user
from app.modules.authentication.exceptions import InvalidTokenError, TokenExpiredError
from app.modules.authorization.dependencies import RequirePermissions
from app.modules.authorization.exceptions import InsufficientPermissionsError
from app.modules.users.exceptions import UserInactiveError, UserNotFoundError
from app.shared.decorators import ErrorResponseSchema


def has_dependency(dependant: Any, target_callable: Callable[..., Any]) -> bool:
    if dependant.call is target_callable:
        return True
    if not dependant.dependencies:
        return False
    return any(has_dependency(d, target_callable) for d in dependant.dependencies)


class OpenAPIAwareRoute(APIRoute):
    def __init__(
        self,
        path: str,
        endpoint: Callable[..., Any],
        **kwargs: Any,
    ) -> None:
        super().__init__(path, endpoint, **kwargs)

        openapi_extra = getattr(self.endpoint, "openapi_extra", {})
        if "responses" in openapi_extra:
            self.responses.update(openapi_extra["responses"])

        if any(
            isinstance(dep.call, RequirePermissions) for dep in self.dependant.dependencies
        ):
            exc_instance = InsufficientPermissionsError()
            status = exc_instance.status_code

            if status not in self.responses:
                self.responses[status] = {
                    "description": "Permission and Authorization errors",
                    "model": ErrorResponseSchema,
                    "content": {"application/json": {"examples": {}}},
                }

            examples = self.responses[status]["content"]["application/json"]["examples"]
            examples["InsufficientPermissionsError"] = {
                "summary": exc_instance.message,
                "value": {"error": exc_instance.message},
            }

        if has_dependency(self.dependant, get_current_user):
            auth_exceptions = [
                InvalidTokenError(),
                TokenExpiredError(),
                UserInactiveError(),
                UserNotFoundError(),
            ]

            for exc in auth_exceptions:
                status_code = exc.status_code

                if status_code not in self.responses:
                    self.responses[status_code] = {
                        "description": "Authentication and User errors",
                        "model": ErrorResponseSchema,
                        "content": {"application/json": {"examples": {}}},
                    }

                auth_examples = self.responses[status_code]["content"]["application/json"][
                    "examples"
                ]
                auth_examples[exc.__class__.__name__] = {
                    "summary": exc.message,
                    "value": {"error": exc.message},
                }
