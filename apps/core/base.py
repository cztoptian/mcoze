from json import JSONDecodeError

import httpx
from abc import ABC, abstractmethod
from fastapi import FastAPI, HTTPException
from fastapi.routing import APIRouter
from fastapi.templating import Jinja2Templates
from httpx import QueryParams

from apps.db.redis_cli import KeyValueStore
from apps.api.routes.custome_route import LogReqContextRoute


class IApp(ABC, FastAPI):

    @abstractmethod
    def add_router(self, router: APIRouter):
        pass


class IModule(ABC):
    templates = Jinja2Templates(directory="templates")

    @abstractmethod
    def initialize(self, app: IApp):
        """Initialize the module."""
        pass


class BaseAPI(ABC):
    cache = KeyValueStore()

    async def http_get(self, url: str, headers: dict = None, cookies: dict = None, params: QueryParams = None) -> dict:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=headers, cookies=cookies, params=params)
                print("response:", response, response.text)
                return response.json()
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

    async def http_post(self, url: str, data=None, headers: dict = None, cookies: dict = None,
                        params: QueryParams = None) -> dict:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, headers=headers, cookies=cookies, params=params, data=data)
                return response.json()
            except JSONDecodeError as e:
                raise HTTPException(status_code=500, detail="您好像请求过于频繁，请稍后再试！")
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))


class BaseRouter(ABC):
    def __init__(self, prefix: str = "", tags: list[str] | None = None):
        self.router = APIRouter(prefix=prefix, tags=tags, route_class=LogReqContextRoute)
        self.setup_routes()

    def add_to_app(self, app: IApp):
        app.add_router(self.router)

    @abstractmethod
    def setup_routes(self):
        pass
