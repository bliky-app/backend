from typing import Annotated

from fastapi import Depends

from app.modules.authentication.dependencies import CurrentUser
from app.modules.authorization.exceptions import InsufficientPermissionsError
from app.modules.authorization.models import UserAssignment
from app.modules.authorization.permissions import Permissions
from app.modules.authorization.repository import RoleRepository
from app.modules.authorization.service import RoleService
from app.shared.dependencies import CurrentDatabaseSession


class RequirePermissions:
    def __init__(self, *permissions: Permissions):
        self.required_permissions = frozenset(str(permission) for permission in permissions)

    async def __call__(
        self,
        current_user: CurrentUser,
        session: CurrentDatabaseSession,
    ) -> list[UserAssignment]:
        role_repository = RoleRepository(session)
        assignments = await role_repository.get_user_assignments(current_user.id)

        if not current_user.is_superuser:
            permissions = set()
            for assignment in assignments:
                if assignment.role and assignment.role.permissions:
                    permissions.update(assignment.role.permissions)

            if not self.required_permissions.issubset(permissions):
                raise InsufficientPermissionsError()

        return list(assignments)


def get_role_service(session: CurrentDatabaseSession) -> RoleService:
    return RoleService(RoleRepository(session))


CurrentRoleService = Annotated[RoleService, Depends(get_role_service)]
