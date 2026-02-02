import json
import os
from uuid import uuid4
from pprint import pprint
from pathlib import Path
from typing import Annotated

import alibabacloud_oss_v2 as oss
from fastapi import Request, Query, HTTPException

from cozepy import COZE_CN_BASE_URL, Coze, TokenAuth

from .dtos.request_dto import UploadFileInput, CreateFileInput
from apps.core.config import OSS_ACCESS_KEY_ID, OSS_ACCESS_KEY_SECRET, OSS_TEMP_DIR, COZE_API_TOKEN


class FileManagerAPI:
    def __init__(self, region: str, endpoint: str, bucket: str):
        self._oss_temp_file_dir_name = OSS_TEMP_DIR
        self._bucket = bucket
        # 从环境变量中加载凭证信息，用于身份验证
        credentials_provider = oss.credentials.StaticCredentialsProvider(OSS_ACCESS_KEY_ID, OSS_ACCESS_KEY_SECRET)

        # 加载SDK的默认配置，并设置凭证提供者
        cfg = oss.config.load_default()
        cfg.credentials_provider = credentials_provider

        # 设置配置中的区域信息
        cfg.region = region
        cfg.endpoint = endpoint

        # 使用配置好的信息创建OSS客户端
        self._client = oss.Client(cfg)

    def upload_file(self, dto: UploadFileInput):
        # 执行上传对象的请求，直接从文件上传
        # 指定存储空间名称、对象名称和本地文件路径

        # 创建一个用于上传文件的对象
        uploader = self._client.uploader()

        # 调用方法执行文件上传操作
        result = uploader.upload_file(
            oss.PutObjectRequest(
                bucket=self._bucket,  # 指定目标存储空间
                key=dto.key,  # 指定文件在OSS中的名称
            ),
            filepath=dto.file_path  # 指定本地文件的位置
        )

        return result

    def get_url(self, key: str, token: Annotated[str, Query(description="token")] = "temp"):
        exist = self.is_object_exist(key, token)
        if not exist:
            raise HTTPException(status_code=404, detail="文件不存在")

        # 生成预签名的GET请求
        pre_result = self._client.presign(
            oss.GetObjectRequest(
                bucket=self._bucket,  # 指定存储空间名称
                key=f"{token}/{key}",  # 指定对象键名
            )
        )

        return pre_result

    def link_reader(self, url: str):
        # Init the Coze client through the access_token.
        coze = Coze(auth=TokenAuth(token=COZE_API_TOKEN), base_url=COZE_CN_BASE_URL)

        # Create a workflow instance in Coze, copy the last number from the web link as the workflow's ID.
        workflow_id = '7584324686328168498'

        # Call the coze.workflows.runs.create method to create a workflow run. The create method
        # is a non-streaming chat and will return a WorkflowRunResult class.
        workflow = coze.workflows.runs.create(
            workflow_id=workflow_id,
            parameters={
                "url": url,
                "is_async": True
            }
        )
        try:

            result = json.loads(workflow.data)
            if not result.get("data"):
                result["data"] = {
                    "content": "",
                    "title": "",
                    "images": []
                }
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail="内容提取失败")

    # 判断文件是否存在
    def is_object_exist(self, key: str, token: Annotated[str, Query(description="token")] = "temp"):
        # 调用is_object_exist方法检查指定的对象是否存在于指定的存储空间中
        result = self._client.is_object_exist(
            bucket=self._bucket,
            key=f"{token}/{key}",
        )

        return result

    def create_file(self, dto: CreateFileInput, token: Annotated[str, Query(description="token")] = "temp"):
        file_name = f"{dto.title}-{uuid4()}.{dto.suffix}"
        exist = self.is_object_exist(file_name, token)
        print("File exist:", f"{file_name}", exist)
        if exist:
            raise HTTPException(status_code=409, detail="文件已存在")
        project_root = self._get_project_root()
        file_path = project_root / self._oss_temp_file_dir_name / file_name
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(str(file_path), "wb") as f:
            f.write(dto.content.encode("utf-8"))
        result = self.upload_file(UploadFileInput(key=f"{token}/{file_name}", file_path=str(file_path)))
        os.remove(file_path)

        if result.status_code != 200:
            raise HTTPException(status_code=result.status_code, detail="文件上传失败")

        result = self.get_url(file_name, token)
        return {"url": result.url, "expiration": result.expiration}

    # 在当前文件路径向上查找项目根目录（依据 .git / pyproject.toml / setup.py）
    def _get_project_root(self) -> Path:
        p = Path(__file__).resolve()
        for parent in p.parents:
            if (parent / ".git").exists() or (parent / ".env").exists() or (parent / "pyproject.toml").exists() or (
                    parent / "setup.py").exists():
                return parent
        return p.parents[-1]
