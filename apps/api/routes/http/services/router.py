from fastapi import APIRouter

from apps.core.base import BaseRouter, IApp
from .api import API
from .schemas import GenerateImageInput, GenerateImageResponse


class Router(BaseRouter):
    def add_to_app(self, app: IApp):
        app.add_router(self.router)

    def __init__(self, api: API):
        self.router = APIRouter(prefix="/services", tags=["services"])
        self.api = api
        self.setup_routes()

    def setup_routes(self):
        self.router.add_api_route(
            "/generate_image",
            self.generate_image,
            methods=["POST"],
            description="根据提示词和参考图片生成装修效果图",
            summary="根据提示词和参考图片生成装修效果图")

        self.router.add_api_route(
            "/read_file",
            self.read_file,
            methods=["GET"],
            description="读取文件内容",
            summary="读取文件内容"
        )

    async def generate_image(self, api_key: str, image_input: GenerateImageInput) -> GenerateImageResponse:
        return await self.api.generate_image(api_key, image_input)

    def read_file(self, url: str):
        return self.api.read_file(url)
