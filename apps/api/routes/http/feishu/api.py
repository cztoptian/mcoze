import json
from typing import List
from urllib.parse import quote_plus

from fastapi import HTTPException

import httpx

from apps.core.base import BaseAPI
from .schemas import GetAuthorizationCodeResponse, GetUserAccessTokenResponse, AddRecordsInput
from .settings import settings


class API(BaseAPI):
    async def batch_data(self):
        pass

    async def get_authorization_code(self, client_id: str):
        callback_url = quote_plus(settings.redirect_url)
        scope = "bitable:app%20base:record:create%20offline_access%20base:app:create"
        url = f"https://accounts.feishu.cn/open-apis/authen/v1/authorize?client_id={client_id}&response_type=code&redirect_uri={callback_url}&scope={scope}"
        return GetAuthorizationCodeResponse(authorization_url=url)

    async def get_user_access_token(self, client_id: str, client_secret: str, code: str):
        url = "https://open.feishu.cn/open-apis/authen/v2/oauth/token"
        headers = {
            "Content-Type": "application/json; charset=utf-8"
        }

        redirect_uri = quote_plus(settings.redirect_url)
        payload = {
            "grant_type": "authorization_code",
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "redirect_uri": redirect_uri
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=headers)

                result = response.json()
                print("get_user_access_token", result)
                if "error" in result:
                    raise HTTPException(status_code=400,
                                        detail="获取用户访问令牌失败: " + result.get("error_description", "未知错误"))
                return GetUserAccessTokenResponse(**response.json())
            except Exception as e:
                raise HTTPException(status_code=500, detail="调用获取用户访问令牌接口失败")

    async def add_records(self, access_token: str, app_token: str, table_id: str, records: List | str):
        url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records/batch_create"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }
        if isinstance(records, str):
            records = json.loads(records)

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json={"records": records}, headers=headers)

                result = response.json()
                if "error" in result:
                    raise HTTPException(status_code=400,
                                        detail="写入飞书多维表格失败: " + result.get("error_description", "未知错误"))
                return {"message": "插入成功。"}
            except Exception as e:
                raise HTTPException(status_code=500, detail="写入飞书多维表格失败" + str(e))

    async def create_table_app(self, access_token: str, name: str, folder_token: str = None):
        url = "https://open.feishu.cn/open-apis/bitable/v1/apps"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }

        data = {
            "folder_token": folder_token or "",
            "name": name
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=data, headers=headers)

                result = response.json()
                if "error" in result:
                    raise HTTPException(status_code=400,
                                        detail="创建飞书多维表格应用失败: " + result.get("error_description",
                                                                                         "未知错误"))
                return {
                    **result["data"]["app"]
                }
            except Exception as e:
                raise HTTPException(status_code=500, detail="创建飞书多维表格应用失败" + str(e))

    async def create_table(self, access_token: str, app_token: str, table_name: str, view_name: str):
        url = "https://open.feishu.cn/open-apis/bitable/v1/apps/:app_token/tables"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }

        data = {
            "table": {
                "default_view_name": view_name,
                "fields": [],
                "name": table_name
            }
        }

        params = {
            "app_token": app_token
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=data, headers=headers, params=params)

                result = response.json()
                if "error" in result:
                    raise HTTPException(status_code=400,
                                        detail="创建飞书多维表格应用失败: " + result.get("error_description",
                                                                                         "未知错误"))
                return {
                    **result["data"]["app"]
                }
            except Exception as e:
                raise HTTPException(status_code=500, detail="创建飞书多维表格应用失败" + str(e))
