from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.authorization.models import Role, UserAssignment
from app.modules.authorization.schemas import (
    RoleCreate,
    RoleUpdate,
    UserAssignmentCreate,
    UserAssignmentDelete,
)
from app.shared.base_repository import BaseRepository

UserAssignmentRepositoryType = BaseRepository[UserAssignment, UserAssignmentCreate, BaseModel]


class RoleRepository(BaseRepository[Role, RoleCreate, RoleUpdate]):
    def __init__(self, session: AsyncSession):
        super().__init__(model=Role, session=session)

        self.user_assignment_repository = UserAssignmentRepositoryType(
            model=UserAssignment,
            session=session,
        )

    async def _get_user_assignment(self, user_id: int, role_id: int) -> UserAssignment | None:
        stmt = (
            select(UserAssignment)
            .where(UserAssignment.user_id == user_id, UserAssignment.role_id == role_id)
            .options(selectinload(UserAssignment.role))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_assignments(self, user_id: int) -> list[UserAssignment]:
        stmt = (
            select(UserAssignment)
            .where(UserAssignment.user_id == user_id)
            .options(selectinload(UserAssignment.role))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def assign_role_to_user(self, data: UserAssignmentCreate) -> UserAssignment:
        return await self.user_assignment_repository.create(data)

    async def unassign_role_from_user(self, data: UserAssignmentDelete) -> UserAssignment | None:
        stmt = (
            delete(UserAssignment)
            .where(UserAssignment.user_id == data.user_id, UserAssignment.role_id == data.role_id)
            .returning(UserAssignment)
        )
        result = await self.session.execute(stmt)
        deleted_assignment = result.scalar_one_or_none()

        if deleted_assignment:
            await self.session.commit()

        return deleted_assignment
