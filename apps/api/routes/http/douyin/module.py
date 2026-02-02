from apps.core.base import IModule, IApp
from .api import API
from .router import Router


class DouyinModule(IModule):
    def initialize(self, app: IApp):
        api = API()
        Router(api).add_to_app(app)
