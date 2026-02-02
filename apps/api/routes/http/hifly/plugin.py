from fastapi import APIRouter, FastAPI

from apps.api.routes.custome_route import new_router
from apps.core.plugins import IPlugin
from .exceptions import HiflyException, hifly_exception_handler
from .api import HiflyAPI

# 客户端断开连接 starlette.requests.ClientDisconnect

class HiflyPlugin(IPlugin):
    def __init__(self):
        print("Hifly Plugin initialized")
        hifly = HiflyAPI()
        self._router = new_router()

        # 2.1 数字人克隆
        self._router.add_api_route("/avatar/by_video", hifly.create_avatar_by_video, methods=["POST"],
                                   description="创建视频数字人", summary="创建视频数字人",name="创建视频数字人")
        self._router.add_api_route("/avatar/by_image", hifly.create_avatar_by_image, methods=["POST"],
                                   description="创建图片数字人", summary="创建图片数字人",name="创建图片数字人")
        self._router.add_api_route("/avatar/list", hifly.avatar_list, methods=["GET"],
                                   description="查询公共数字人", summary="查询公共数字人",name="查询公共数字人")
        self._router.add_api_route("/avatar/task", hifly.get_avatar_task, methods=["GET"],
                                   description="查询数字人任务状态", summary="查询数字人任务状态",name="查询数字人任务状态")

        # 2.2 声音克隆
        self._router.add_api_route("/voice/create", hifly.create_voice, methods=["POST"], description="创建声音",
                                   summary="创建声音",name="创建声音")
        self._router.add_api_route("/voice/edit", hifly.edit_voice, methods=["POST"], description="修改声音的参数",
                                   summary="修改声音的参数",name="修改声音的参数")
        self._router.add_api_route("/voice/list", hifly.list_voice, methods=["GET"], description="查询声音列表",
                                   summary="查询声音列表",name="查询声音列表")
        self._router.add_api_route("/voice/task", hifly.get_voice_task, methods=["GET"],
                                   description="获取创建声音任务状态", summary="获取创建声音任务状态",name="获取创建声音任务状态")

        # 2.3 创作
        self._router.add_api_route("/video/audio", hifly.create_by_audio, methods=["POST"],
                                   description="视频创作（声音驱动）", summary="视频创作（声音驱动）",name="视频创作（声音驱动）")

        self._router.add_api_route("/video/tts", hifly.create_by_tts, methods=["POST"],
                                   description="视频创作（文本驱动）", summary="视频创作（文本驱动）",name="视频创作（文本驱动）")

        self._router.add_api_route("/audio/tts", hifly.create_audio_by_tts, methods=["POST"],
                                   description="音频创作", summary="音频创作",name="音频创作")

        self._router.add_api_route("/video/task", hifly.get_video_task, methods=["GET"],
                                   description="查看创作任务状态", summary="查看创作任务状态",name="查看创作任务状态")

        # 2.4 系统
        self._router.add_api_route("/upload_file", hifly.upload_file, methods=["POST"], description="上传文件",
                                   summary="上传文件",name="上传文件")
        self._router.add_api_route("/create_upload_url", hifly.create_upload_url, methods=["POST"],
                                   description="获取上传文件地址", summary="获取上传文件地址",name="获取上传文件地址")

        # 快速创建视频
        self._router.add_api_route("/video/simple/audio", hifly.simple_create_by_audio, methods=["POST"],
                                   description="快速通过音频创建视频Audio", summary="快速通过音频创建视频Audio",name="快速通过音频创建视频Audio")

        self._router.add_api_route("/video/simple/tts", hifly.simple_create_by_tts, methods=["POST"],
                                   description="快速通过文本创建视频TTS", summary="快速通过文本创建视频TTS",
                                   name="快速通过文本创建视频TTS")

        self._router.add_api_route("/video/simple/status",hifly.simple_get_video_task,methods=["GET"],
                                   description="快速查询创建视频状态", summary="快速查询创建视频状态",name="快速查询创建视频状态")


    def initialize(self, app: FastAPI, router: APIRouter | None = None) -> None:
        _router = router or app
        _router.include_router(self._router, tags=["hifly"], prefix="/hifly")
        app.exception_handler(HiflyException)(hifly_exception_handler)
