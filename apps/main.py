import time

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from apps.api.routes.api import router, websocket_router
from apps.core.config import DEBUG, LANGUAGE, SECRET_NAME, VERSION
from apps.core.event import life_span
from apps.core.exceptions import CustomException
import fastapi_cdn_host

from apps.api.routes.http.hifly import HiflyPlugin  # 飞影数字人异常处理器
from apps.api.routes.http.file_manager import FileManagerPlugin  # 文件管理插件
from apps.api.routes.http.av_utils import AVUtilsPlugin
from apps.core.plugins import IPlugin

from apps.api.routes.http.feishu import FeishuModule
from apps.api.routes.http.static import StaticModule
from apps.api.routes.http.services import ServiceModule
from apps.api.routes.http.douyin import DouyinModule

from apps.application import App


def get_application() -> FastAPI:
    application = App(
        title=SECRET_NAME,
        debug=DEBUG,
        version=VERSION,
        description=SECRET_NAME,
        lifespan=life_span,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.add_middleware(
        GZipMiddleware,
        minimum_size=1000
    )

    def add_plugin(*plugins: IPlugin):
        for plugin in plugins:
            plugin.initialize(application, router)

    application.add_module(
        FeishuModule(), StaticModule(), ServiceModule(), DouyinModule())

    application.start_up()
    add_plugin(HiflyPlugin(), FileManagerPlugin(), AVUtilsPlugin())  # 飞影数字人插件

    application.include_router(router, prefix="/api")
    application.include_router(websocket_router, prefix="/ws")

    return application


app = get_application()
fastapi_cdn_host.patch_docs(app)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["request-process-Time"] = str(round(process_time / 1000, 2))
    return response


# 全局异常处理器
@app.exception_handler(CustomException)
async def global_exception_handler(request, exc):
    if isinstance(exc, CustomException):
        code = exc.code
        data = exc.data
        if LANGUAGE.upper() == "CHINESE":
            message = exc.message
        else:
            message = exc.message
    else:
        code = exc.status_code
        message = exc.detail
        data = {}
    return JSONResponse(
        status_code=exc.code,
        content={
            "code": code,
            "message": message,
            "data": data,
        },
    )
