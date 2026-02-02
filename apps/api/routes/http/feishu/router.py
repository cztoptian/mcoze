from fastapi import APIRouter, FastAPI

from apps.core.base import BaseRouter, IApp
from .api import API
from .schemas import AddRecordsInput


class Router(BaseRouter):

    def add_to_app(self, app: IApp):
        app.add_router(self._router)

    def __init__(self, api: API):
        self._router = APIRouter(prefix="/feishu", tags=["feishu"])
        self.api = api
        self.setup_routes()

    def setup_routes(self):
        self._router.add_api_route(
            "/get_authorization_code",
            self.api.get_authorization_code,
            methods=["GET"],
            description="获取飞书授权网页地址",
            summary="获取飞书授权网页地址"
        )

        self._router.add_api_route(
            "/get_user_access_token",
            self.api.get_user_access_token,
            methods=["GET"],
            description="获取用户访问令牌",
            summary="获取用户访问令牌"
        )

        self._router.add_api_route(
            "/add_records",
            self.add_records,
            methods=["POST"],
            description="添加数据记录到飞书表格",
            summary="添加数据记录到飞书表格"
        )

        self._router.add_api_route(
            "/create_table_app",
            self.api.create_table_app,
            methods=["POST"],
            description="创建飞书表格应用",
            summary="创建飞书表格应用"
        )

    async def add_records(self, dto: AddRecordsInput):
        return await self.api.add_records(dto.access_token, dto.app_token, dto.table_id, dto.records)
