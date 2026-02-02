from fastapi import Request
from fastapi.responses import HTMLResponse
from apps.core.base import IModule, IApp
from .api import API
from .router import Router

from .settings import settings
from apps.core.settings import settings as app_settings


class FeishuModule(IModule):
    def initialize(self, app: IApp):
        api = API()
        Router(api).add_to_app(app)

        @app.get("/feishu/authorize", response_class=HTMLResponse)
        async def authorize(request: Request, code: str = None):
            redirect_uri = settings.redirect_url
            base_url = app_settings.base_url
            print("Feishu authorize code:", code)
            return self.templates.TemplateResponse("authorize.html",
                                                   {
                                                       "request": request,
                                                       "redirect_uri": redirect_uri,
                                                       "code": code,
                                                       "base_url": base_url
                                                   })
