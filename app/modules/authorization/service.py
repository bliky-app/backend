from sqlalchemy.exc import IntegrityError

from app.modules.authorization.exceptions import (
    HierarchyLevelError,
    RoleNotFoundError,
    SystemRoleDeleteError,
    UserAssignmentExistsError,
    UserAssignmentNotFoundError,
)
from app.modules.authorization.models import Role, UserAssignment
from app.modules.authorization.repository import RoleRepository
from app.modules.authorization.schemas import (
    RoleCreate,
    RoleUpdate,
    UserAssignmentCreate,
    UserAssignmentDelete,
)
from app.shared.schemas import PaginatedResponse, PaginationParams


class RoleService:
    def __init__(self, repository: RoleRepository):
        self.repository = repository

    async def get_role(self, role_id: int) -> Role:
        role = await self.repository.get_by_id(role_id)
        if not role:
            raise RoleNotFoundError()

        return role

    async def get_all_roles(self, pagination: PaginationParams) -> PaginatedResponse[Role]:
        items, total = await self.repository.get_all(
            offset=pagination.offset, limit=pagination.limit
        )
        return PaginatedResponse(
            items=items,
            total=total,
            offset=pagination.offset,
            limit=pagination.limit,
        )

    async def create_role(self, data: RoleCreate, current_user_level: int) -> Role:
        if data.hierarchy_level < current_user_level:
            raise HierarchyLevelError()

        return await self.repository.create(data)

    async def update_role(self, role_id: int, data: RoleUpdate, current_user_level: int) -> Role:
        role = await self.get_role(role_id)

        if role.hierarchy_level < current_user_level:
            raise HierarchyLevelError()

        if data.hierarchy_level is not None and data.hierarchy_level < current_user_level:
            raise HierarchyLevelError()

        return await self.repository.update(role, data)

    async def delete_role(self, role_id: int, current_user_level: int) -> None:
        role = await self.get_role(role_id)

        if role.hierarchy_level < current_user_level:
            raise HierarchyLevelError()

        if role.is_system:
            raise SystemRoleDeleteError()

        await self.repository.hard_delete(role_id)

    async def assign_role_to_user(
        self, data: UserAssignmentCreate, current_user_level: int
    ) -> UserAssignment:
        role = await self.get_role(data.role_id)
        if role.hierarchy_level < current_user_level:
            raise HierarchyLevelError()

        try:
            return await self.repository.assign_role_to_user(data)
        except IntegrityError:
            raise UserAssignmentExistsError() from None

    async def unassign_role_from_user(
        self, data: UserAssignmentDelete, current_user_level: int
    ) -> None:
        role = await self.get_role(data.role_id)
        if role.hierarchy_level < current_user_level:
            raise HierarchyLevelError()

        deleted_assignment = await self.repository.unassign_role_from_user(data)

        if not deleted_assignment:
            raise UserAssignmentNotFoundError()

    async def get_user_assignments(self, user_id: int) -> list[UserAssignment]:
        return await self.repository.get_user_assignments(user_id)
