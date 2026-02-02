from fastapi import Request,Response
from starlette.responses import JSONResponse

from .exception import HiflyException


async def hifly_exception_handler(request:Request, exc:HiflyException) -> Response:
    return JSONResponse(
        status_code=exc.statue_code,
        content={
            "code": exc.code,
            "message": exc.message
        }
    )