from enum import IntEnum, StrEnum


class StatusCode(IntEnum):
    SUCCESS = 200
    ERROR = 500
    NO_PERMISSIONS = 300


class MessageCode(StrEnum):
    SUCCESS = "success"
    ERROR = "error"
    NO_PERMISSIONS = "has_no_permissions"
