from pydantic import BaseModel
from typing import List


class OCRItem(BaseModel):
    bbox: List[List[float]]
    text: str
    score: float


class OCRResponse(BaseModel):
    items: List[OCRItem]
