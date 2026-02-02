from typing import List, Literal

from pydantic import BaseModel


class GenerateImageInput(BaseModel):
    model: str = "doubao-seedream-4-5-251128"
    prompt: str
    images: str | List[str] | None = None
    response_format: str = "url"
    size: Literal["2K", "4K"] = "2K"
    stream: bool = False
    watermark: bool = False
