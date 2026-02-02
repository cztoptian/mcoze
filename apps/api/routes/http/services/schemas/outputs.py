from pydantic import BaseModel


class GenerateImageResponse(BaseModel):
    image_url: str
