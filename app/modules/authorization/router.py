from typing import Annotated, Any

from fastapi import APIRouter, Depends, status

from app.modules.authorization.dependencies import CurrentRoleService, RequirePermissions
from app.modules.authorization.exceptions import (
    HierarchyLevelError,
    RoleNotFoundError,
    SystemRoleDeleteError,
    UserAssignmentExistsError,
    UserAssignmentNotFoundError,
)
from app.modules.authorization.models import UserAssignment
from app.modules.authorization.permissions import Permissions
from app.modules.authorization.schemas import (
    RoleCreate,
    RoleResponse,
    RoleUpdate,
    UserAssignmentCreate,
    UserAssignmentDelete,
    UserAssignmentResponse,
)
from app.shared.decorators import expected_errors
from app.shared.routing import OpenAPIAwareRoute
from app.shared.schemas import PaginatedResponse, PaginationParams

router = APIRouter(
    prefix="/roles",
    tags=["Authorization"],
    route_class=OpenAPIAwareRoute,
)


def _get_user_level(assignments: list[UserAssignment]) -> int:
    levels = [
        assignment.role.hierarchy_level for assignment in assignments if assignment.role is not None
    ]
    return min(levels) if levels else 32767 + 1  # SmallInteger max + 1


@router.get(
    "/",
    response_model=PaginatedResponse[RoleResponse],
    dependencies=[Depends(RequirePermissions(Permissions.ROLES_READ))],
)
async def get_all_roles(
    service: CurrentRoleService,
    pagination: Annotated[PaginationParams, Depends()],
) -> Any:
    return await service.get_all_roles(pagination)


@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
)
@expected_errors(HierarchyLevelError)
async def create_role(
    data: RoleCreate,
    service: CurrentRoleService,
    assignments: Annotated[
        list[UserAssignment], Depends(RequirePermissions(Permissions.ROLES_MANAGE))
    ],
) -> Any:
    return await service.create_role(data, _get_user_level(assignments))


@router.get(
    "/{role_id}",
    response_model=RoleResponse,
    dependencies=[Depends(RequirePermissions(Permissions.ROLES_READ))],
)
@expected_errors(RoleNotFoundError)
async def get_role(
    role_id: int,
    service: CurrentRoleService,
) -> Any:
    return await service.get_role(role_id)


@router.patch(
    "/{role_id}",
    response_model=RoleResponse,
)
@expected_errors(RoleNotFoundError, HierarchyLevelError)
async def update_role(
    role_id: int,
    data: RoleUpdate,
    service: CurrentRoleService,
    assignments: Annotated[
        list[UserAssignment], Depends(RequirePermissions(Permissions.ROLES_MANAGE))
    ],
) -> Any:
    return await service.update_role(role_id, data, _get_user_level(assignments))


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
@expected_errors(RoleNotFoundError, HierarchyLevelError, SystemRoleDeleteError)
async def delete_role(
    role_id: int,
    service: CurrentRoleService,
    assignments: Annotated[
        list[UserAssignment], Depends(RequirePermissions(Permissions.ROLES_MANAGE))
    ],
) -> None:
    await service.delete_role(role_id, _get_user_level(assignments))


@router.get(
    "/users/{user_id}",
    response_model=list[UserAssignmentResponse],
    dependencies=[Depends(RequirePermissions(Permissions.ROLES_READ))],
)
async def get_user_assignments(
    user_id: int,
    service: CurrentRoleService,
) -> Any:
    return await service.get_user_assignments(user_id)


@router.post(
    "/users/{user_id}",
    response_model=UserAssignmentResponse,
    status_code=status.HTTP_201_CREATED,
)
@expected_errors(RoleNotFoundError, HierarchyLevelError, UserAssignmentExistsError)
async def assign_role_to_user(
    data: UserAssignmentCreate,
    service: CurrentRoleService,
    assignments: Annotated[
        list[UserAssignment], Depends(RequirePermissions(Permissions.ROLES_ASSIGN))
    ],
) -> Any:
    return await service.assign_role_to_user(data, _get_user_level(assignments))


@router.delete(
    "/users/{user_id}/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
@expected_errors(RoleNotFoundError, HierarchyLevelError, UserAssignmentNotFoundError)
async def unassign_role_from_user(
    data: UserAssignmentDelete,
    service: CurrentRoleService,
    assignments: Annotated[
        list[UserAssignment], Depends(RequirePermissions(Permissions.ROLES_ASSIGN))
    ],
) -> None:
    await service.unassign_role_from_user(data, _get_user_level(assignments))
