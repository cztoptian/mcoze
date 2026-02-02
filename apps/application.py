from typing import List

from fastapi import APIRouter

from apps.core.base import IModule, IApp


class App(IApp):
    modules: List[IModule] = []

    def add_router(self, router: APIRouter):
        self.include_router(router, prefix="/api")

    def add_module(self, *module: IModule) -> None:
        self.modules.extend(module)

    def start_up(self):
        for module in self.modules:
            module.initialize(self)
