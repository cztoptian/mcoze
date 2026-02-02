from fastapi import FastAPI, APIRouter

from apps.api.routes.custome_route import new_router
from apps.core.config import OSS_REGION, OSS_ENDPOINT, OSS_BUCKET
from apps.core.plugins import IPlugin
from .api import FileManagerAPI


class FileManagerPlugin(IPlugin):
    def __init__(self):
        oss_config = {
            "region": OSS_REGION,
            "endpoint": OSS_ENDPOINT,
            "bucket": OSS_BUCKET
        }
        api = FileManagerAPI(**oss_config)
        self._router = new_router()
        self._init_router(api)

    def _init_router(self, api: FileManagerAPI):
        self._router.add_api_route("/file/create", api.create_file, methods=["POST"], description="文件上传",
                                   summary="文件上传", name="文件上传")

        self._router.add_api_route("/file/url", api.get_url, methods=["GET"], description="获取文件下载链接",
                                   summary="获取文件下载链接", name="获取文件下载链接")

        self._router.add_api_route("/file/exist", api.is_object_exist, methods=["GET"], description="判断文件是否存在",
                                   summary="判断文件是否存在", name="判断文件是否存在")

        self._router.add_api_route("/link/reader", api.link_reader, methods=["GET"],
                                   description="获取网页、pdf、doc、docx、xlsx、csv、text 内容时，使用此工具，可以获取url链接下的标题和内容。",
                                   summary="链接提取", name="判断文件是否存在")

    def initialize(self, app: FastAPI, router: APIRouter | None = None) -> None:
        _router = router or app
        _router.include_router(self._router, tags=["File Manager"], prefix="/file_manager")
