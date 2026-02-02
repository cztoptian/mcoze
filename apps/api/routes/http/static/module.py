from fastapi import FastAPI

from apps.core.base import IModule

from fastapi.staticfiles import StaticFiles


class StaticModule(IModule):
    def initialize(self, app: FastAPI):
        app.mount("/static", StaticFiles(directory="static"), name="static")
