#!/usr/bin/python3
# -*- coding:utf-8 -*-
import asyncio
import json

from fastapi import APIRouter
from starlette.websockets import WebSocket


router = APIRouter()


@router.websocket("/{session_id}/chatroom")
async def ai_chat(websocket: WebSocket, session_id: str):
    await websocket.accept()
    try:
        while True:
            receive_text = await websocket.receive_text()
            if receive_text == "ping":
                asyncio.create_task(websocket.send_text("pong"))
            else:
                json_message = json.loads(receive_text)
                asyncio.create_task(websocket.send_json(json_message))
    except Exception as e:
        print(e)
