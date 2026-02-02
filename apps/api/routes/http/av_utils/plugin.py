from fastapi import FastAPI, APIRouter

from apps.api.routes.custome_route import new_router
from apps.api.routes.http.av_utils.api import AvUtils
from apps.core.plugins import IPlugin


class AVUtilsPlugin(IPlugin):
    def __init__(self):
        util = AvUtils()
        self.router  = new_router()
        self.router.add_api_route("/get_video_info",util.handler,methods=["POST"],description="获取抖音视频信息",summary="获取抖音视频信息")
        self.router.add_api_route("/get_video_text",util.get_text_by_ali,methods=["POST"],description="获取音频文案",summary="获取音频文案")

    def initialize(self, app: FastAPI, router: APIRouter | None = None) -> None:
        router = router or app
        router.include_router(self.router,prefix="/avutils",tags=["avutils"])