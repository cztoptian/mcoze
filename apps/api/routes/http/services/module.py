from apps.core.base import IModule, IApp
from .router import Router
from .api import API


class ServiceModule(IModule):
    def initialize(self, app: IApp):
        api = API()
        Router(api).add_to_app(app)
