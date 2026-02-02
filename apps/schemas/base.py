from typing import Optional

from pydantic import BaseModel

from apps.core.status_code import StatusCode, MessageCode


class SuccessResponse(BaseModel):
    code: int = StatusCode.SUCCESS
    message: str = MessageCode.SUCCESS
    data: Optional[None | dict | str | list] = None


class ErrorResponse(BaseModel):
    code: int = StatusCode.ERROR
    message: str = MessageCode.ERROR
    data: Optional[None | dict | str] = None
