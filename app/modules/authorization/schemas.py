from pydantic import BaseModel, Field, field_validator

from app.modules.authorization.permissions import Permissions
from app.shared.schemas import BaseResponseSchema, IdMixin, TimestampMixin

_valid_permissions = frozenset(str(permission) for permission in Permissions)


class RoleBase(BaseModel):
    name: str = Field(..., max_length=48)
    hierarchy_level: int = Field(..., ge=0, description="Уровень иерархии (0 - самый высший)")
    permissions: list[str] = Field(
        default_factory=list, description="Список прав (например, ['users:create'])"
    )
    is_system: bool = Field(default=False, description="Системная роль (нельзя удалить)")

    @field_validator("permissions")
    @classmethod
    def validate_permissions(cls, v: list[str]) -> list[str]:
        for permission in v:
            if permission not in _valid_permissions:
                raise ValueError(f"Unknown permission: {permission}.")
        return v


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    name: str | None = Field(None, max_length=48)
    hierarchy_level: int | None = Field(None, ge=0)
    permissions: list[str] | None = None

    @field_validator("permissions")
    @classmethod
    def validate_permissions(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v

        for permission in v:
            if permission not in _valid_permissions:
                raise ValueError(f"Unknown permission: {permission}.")
        return v


class RoleResponse(BaseResponseSchema, IdMixin, RoleBase, TimestampMixin):
    pass


class UserAssignmentCreate(BaseModel):
    user_id: int
    role_id: int


class UserAssignmentDelete(UserAssignmentCreate):
    pass


class UserAssignmentResponse(BaseResponseSchema, IdMixin, UserAssignmentCreate, TimestampMixin):
    role: RoleResponse
