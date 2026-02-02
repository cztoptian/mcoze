import asyncio
import json
import traceback
import typing
from typing import Any

import orjson
from loguru import logger
from starlette import status
from starlette.endpoints import WebSocketEndpoint
from starlette.websockets import WebSocket, WebSocketState

from apps.core.config import err_log
from apps.utils.ref_tasks import RefTasks

Unsize = typing.NewType("Unsize", int)


class ConnectionManager:
    """websocket连接管理"""

    def __init__(self, with_trace=False):
        self.path = None
        self.__active_connections: typing.List[WebSocket] = []
        self.with_trace = with_trace

    # 连接对象
    async def connect(self, websocket: WebSocket):
        """连接"""
        await websocket.accept()
        self.path = websocket.scope.get("path")
        self.__active_connections.append(websocket)

    def get_active_connections_size(self) -> Unsize:
        return Unsize(len(self.__active_connections))

    async def send_json(self, message: dict, websocket: WebSocket):
        """发送dict"""
        await self.__send_json(message, websocket)

    async def send_bytes(self, message: bytes, websocket: WebSocket):
        """发送bytes"""
        await self.__send_bytes(message, websocket)

    async def send_text(self, message: str, websocket: WebSocket):
        """发送string"""
        await self.__send_text(message, websocket)

    async def broadcast_json(self, message: dict):
        """广播dict"""
        await self.__broadcast_json(message)

    async def broadcast_text(self, message: str):
        """广播string"""
        await self.__broadcast_text(message)

    async def broadcast_bytes(self, message: bytes):
        """广播bytes"""
        await self.__broadcast_bytes(message)

    @staticmethod
    async def __send_json(message: dict, websocket: WebSocket):
        """发送dict"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error("{} {}".format(e, traceback.format_exc()))

    @staticmethod
    async def __send_text(message: str, websocket: WebSocket):
        """发送str"""
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error("{} {}".format(e, traceback.format_exc()))

    @staticmethod
    async def __send_bytes(message: bytes, websocket: WebSocket):
        """发送string"""
        try:
            await websocket.send_bytes(message)
        except Exception as e:
            logger.error("{} {}".format(e, traceback.format_exc()))

    async def __broadcast_json(self, message: dict):
        """广播dict"""
        for connection in self.__active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                await self.disconnect(connection)
                logger.error(e)

    async def __broadcast_text(self, message: str):
        """广播string"""
        for connection in self.__active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                await self.disconnect(connection)
                logger.error(e)

    async def __broadcast_bytes(self, message: bytes):
        """广播bytes"""
        for connection in self.__active_connections:
            try:
                await connection.send_bytes(message)
            except Exception as e:
                await self.disconnect(connection)
                logger.error(e)

    async def disconnect(self, websocket: WebSocket):
        """断开连接"""
        try:
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.close()
                logger.info(f"{websocket.client} disconnected")
        except Exception as e:
            logger.error(e)
        if websocket in self.__active_connections:
            self.__active_connections.remove(websocket)


class BaseConnManager(ConnectionManager):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.active_conns = self._ConnectionManager__active_connections
        self.daemon_tasks = RefTasks(logger_done=err_log)
        self.start()

    def start(self):
        pass


class UnboxingData:
    def __init__(self, message, token=None):
        self.message = message
        self.token = token


def _unboxing_without_trace(message: Any) -> UnboxingData:
    try:
        data = json.loads(message)
        if isinstance(data, dict):
            if payload := data.get("payload"):
                row_data = json.dumps(payload)
                return UnboxingData(row_data)
    except json.JSONDecodeError:
        pass
    return UnboxingData(message)


class EchoSeverEndpoint(WebSocketEndpoint):
    """websocket端点"""
    websocket: WebSocket

    def __init__(self, *args, **kwargs):
        """
        _heartbeat: 单位：秒，单次超时时间，如果为None，则不使用主动心跳
        _max_timeout: 单位：秒， 最大超时时间
        headers:  (b"authorization", "tokenxxxxx")
        :param args:
        :param kwargs:
        """
        super().__init__(*args, **kwargs)
        self._heartbeat: float | None = None
        self._max_timeout: int = 30
        self.headers: tuple[bytes, str] = self.scope.get("headers")
        self.path: str = self.scope.get("path")

    async def initializer(self) -> None:
        """初始化"""
        ...

    async def on_connect(self, websocket: WebSocket) -> None:
        raise NotImplementedError

    async def dispatch(self) -> None:
        self.websocket = WebSocket(self.scope, receive=self.receive, send=self.send)
        close_code = status.WS_1000_NORMAL_CLOSURE
        setattr(self.websocket, "timeout_count", 0)
        try:
            await self.on_connect(self.websocket)
            await self.initializer()
            while True:
                try:
                    message = await asyncio.wait_for(self.websocket.receive(), timeout=self._heartbeat)
                    setattr(self.websocket, "timeout_count", 0)
                    if message["type"] == "websocket.receive":
                        data = await self.decode(self.websocket, message)

                        unboxing_data = _unboxing_without_trace(data)
                        await self.on_receive(self.websocket, unboxing_data.message)

                    elif message["type"] == "websocket.disconnect":
                        close_code = int(
                            message.get("code") or status.WS_1000_NORMAL_CLOSURE
                        )
                        break
                except asyncio.TimeoutError:
                    timeout_count = getattr(self.websocket, 'timeout_count', 0)
                    timeout_count += self._heartbeat
                    setattr(self.websocket, "timeout_count", timeout_count)
                    await self.websocket.send_text(f"timeout_count: {timeout_count}")
                    if timeout_count > self._max_timeout:
                        """心跳检测超时主动断开连接"""
                        await self.websocket.send_text("disconnecting")
                        break

        except Exception as exc:
            close_code = status.WS_1011_INTERNAL_ERROR
            raise exc
        finally:
            await self.on_disconnect(self.websocket, close_code)

    async def on_receive(self, websocket: WebSocket, data: typing.Any) -> None:
        if isinstance(data, str):
            try:
                data: dict = orjson.loads(data)
            except orjson.JSONDecodeError:
                pass
            if isinstance(data, dict):
                return await self.on_receive_json(data)

            elif isinstance(data, str):
                return await self.on_receive_str(data)

        elif isinstance(data, bytes):
            return await self.on_receive_bytes(data)

        else:
            pass

    async def on_receive_str(self, data: str):
        """Override to handle an incoming websocket str message"""

    async def on_receive_bytes(self, data: bytes):
        """Override to handle an incoming websocket bytes message"""

    async def on_receive_json(self, data: dict):
        """"Override to handle an incoming websocket bytes message"""

    async def on_disconnect(self, websocket: WebSocket, close_code: int) -> None:
        """Override to handle a disconnecting websocket"""


class BaseWsServer(EchoSeverEndpoint):
    ws_manager = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.daemon_tasks = RefTasks(logger_done=err_log)

    @classmethod
    async def broadcast_json(cls, data):
        return await cls.ws_manager.broadcast_json(data)

    async def on_connect(self, websocket: WebSocket) -> None:
        await self.ws_manager.connect(websocket)

    async def on_disconnect(self, websocket: WebSocket, close_code: int) -> None:
        await self.ws_manager.disconnect(websocket)
