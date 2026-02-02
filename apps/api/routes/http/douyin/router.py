from fastapi import APIRouter

from apps.core.base import BaseRouter, IApp
from .api import API


class Router(BaseRouter):
    def __init__(self, api: API):
        self.api = api
        super().__init__(prefix="/douyin", tags=["douyin"])

    def setup_routes(self):
        self.router.add_api_route(
            "/get_user_all_work_info",
            self.api.get_user_all_work_info,
            methods=["POST"],
            description="获取抖音视频信息",
            summary="获取抖音视频信息"
        )

        self.router.add_api_route(
            "/get_work_info",
            self.api.get_work_info,
            methods=["POST"],
            description="获取单个抖音视频信息",
            summary="获取单个抖音视频信息"
        )

        self.router.add_api_route(
            "/get_user_favorite",
            self.api.get_user_favorite,
            methods=["POST"],
            description="获取用户喜欢的视频列表",
            summary="获取用户喜欢的视频列表"
        )

        self.router.add_api_route(
            "/get_all_collect_videos",
            self.api.get_all_collect_videos,
            methods=["POST"],
            description="获取用户收藏夹列表",
            summary="获取用户收藏夹列表"
        )

        self.router.add_api_route(
            "/get_work_all_out_comment",
            self.api.get_work_all_out_comment,
            methods=["POST"],
            description="获取抖音视频一级评论",
            summary="获取抖音视频一级评论"
        )

        self.router.add_api_route(
            "/parse_comments",
            self.api.parse_comments,
            methods=["POST"],
            description="解析抖音评论数据",
            summary="解析抖音评论数据"
        )

        self.router.add_api_route(
            "/get_resource/{resource_id}",
            self.api.get_resource,
            methods=["GET"],
            description="获取抖音资源信息",
            summary="获取抖音资源信息"
        )

        self.router.add_api_route(
            "/publish_videos",
            self.api.publish_videos,
            methods=["POST"],
            description="发布抖音视频",
            summary="发布抖音视频"
        )
