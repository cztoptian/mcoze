from fastapi import APIRouter

from apps.api.routes.http import maintain, ocr, video_info, knowledge
from apps.api.routes.websocket import chat

router = APIRouter()
websocket_router = APIRouter()

# http
router.include_router(maintain.router, tags=["maintain"], prefix="/maintain")
router.include_router(ocr.router, tags=["OCR"], prefix="/ocr")
router.include_router(video_info.router, tags=["video_info"], prefix="/get-video-url")
router.include_router(knowledge.router, tags=["knowledge"], prefix="/knowledge")

# websocket
websocket_router.include_router(chat.router, tags=["chat"], prefix="/ai")
