from app.core.setup.exceptions import AppException


class InsufficientPermissionsError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=403, message="insufficient_permissions")


class RoleNotFoundError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=404, message="role_not_found")


class SystemRoleDeleteError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=403, message="cannot_delete_system_role")


class UserAssignmentExistsError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=409, message="user_assignment_already_exists")


class UserAssignmentNotFoundError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=404, message="user_assignment_not_found")


class HierarchyLevelError(AppException):
    def __init__(self) -> None:
        super().__init__(status_code=403, message="hierarchy_level_too_low")
