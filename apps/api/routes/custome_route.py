import json
import traceback
from typing import Any, Callable

from fastapi import APIRouter, Request, Response
from fastapi.types import DecoratedCallable
from fastapi.routing import APIRoute

from apps.core.config import logger_req_get, logger_req_post


def try_format(body):
    try:
        rs = json.loads(body)
        rs = json.dumps(rs, indent=4, ensure_ascii=False)
    except Exception as exc:
        rs = body
    return rs


class LogReqContextRoute(APIRoute):
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()

        async def custom_route_handler(request: Request) -> Response:
            req_id = id(request)
            req_info = {
                "id": req_id,
                "method": request.method,
                # "headers": request.headers.items(),
                "param": request.query_params.items(),
                "client": request.client,
            }
            if request.method == "GET":
                logger_req = logger_req_get
            else:
                logger_req = logger_req_post
            try:
                response = await original_route_handler(request)
            except Exception as exc:
                logger_req.error(f"error new request \"{request.url.path}\": {req_info}: {traceback.format_exc()}")
                body = await request.body()
                req_body = try_format(body)
                logger_req.error(f"detail [{req_id}]\n<<<<<<<<<<<< \n{req_body}\n============")
                raise exc
            body = await request.body()
            req_body = try_format(body)
            res_body = try_format(response.body)
            logger_req.info(f"new request \"{request.url.path}\": {req_info}")
            logger_req.info(f"detail [{req_id}]\n<<<<<<<<<<<< \n{req_body}\n>>>>>>>>>>>>\n{res_body}\n============")
            return response

        return custom_route_handler


class AutoSlashAPIRouter(APIRouter):
    # 自动添加 "/" 在路径的末尾，参考：
    # https://github.com/tiangolo/fastapi/discussions/7298
    def api_route(
            self, path: str, *, include_in_schema: bool = True, **kwargs: Any
    ) -> Callable[[DecoratedCallable], DecoratedCallable]:
        if path.endswith("/") and len(self.prefix + path) >= 1:
            path = path[:-1]

        add_path = super().api_route(
            path, include_in_schema=include_in_schema, **kwargs
        )

        alternate_path = path + "/"
        add_alternate_path = super().api_route(
            alternate_path, include_in_schema=False, **kwargs
        )

        def decorator(func: DecoratedCallable) -> DecoratedCallable:
            add_alternate_path(func)
            return add_path(func)

        return decorator


def new_router():
    return AutoSlashAPIRouter(route_class=LogReqContextRoute)
