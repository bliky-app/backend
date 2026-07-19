from dataclasses import dataclass
from enum import Enum, StrEnum


class PermissionGroup(StrEnum):
    USERS = "users"
    ROLES = "roles"


@dataclass(frozen=True)
class PermissionInfo:
    group: PermissionGroup
    action: str
    description: str

    def __str__(self) -> str:
        return f"{self.group.value}:{self.action}"


class Permissions(Enum):
    ROLES_READ = PermissionInfo(PermissionGroup.ROLES, "read", "roles_read")
    ROLES_MANAGE = PermissionInfo(PermissionGroup.ROLES, "manage", "roles_manage")
    ROLES_ASSIGN = PermissionInfo(PermissionGroup.ROLES, "assign", "roles_assign")

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def get_all_permissions(cls) -> list[dict[str, str]]:
        return [
            {
                "code": str(permission),
                "group": permission.value.group.value,
                "action": permission.value.action,
                "description": permission.value.description,
            }
            for permission in cls
        ]
