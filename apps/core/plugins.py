from abc import ABC, abstractmethod

from fastapi import APIRouter, FastAPI


class IPlugin(ABC):

    @abstractmethod
    def initialize(self, app: FastAPI,router:APIRouter | None=None) -> None:
        pass
