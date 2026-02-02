from typing import List, Literal

from fastapi import HTTPException
from volcenginesdkarkruntime import AsyncArk


class VolcengineError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class LLMModel:

    @classmethod
    def get_volcengine_model(cls, api_key):
        return AsyncArk(api_key=api_key, base_url="https://ark.cn-beijing.volces.com/api/v3")

    @classmethod
    async def generate_image(cls, api_key: str, prompt: str, *, images: str | List[str] | None = None,
                             model: str = "doubao-seedream-4-5-251128", size: Literal["2K", "4K"] = "2K",
                             stream: bool = False) -> str:
        client = cls.get_volcengine_model(api_key)
        try:
            response = await client.images.generate(
                model=model,
                prompt=prompt,
                image=images,
                response_format="url",
                size=size,
                stream=stream,
                watermark=False
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail="调用图像生成接口失败: " + str(e))
            # raise VolcengineError(code=500, message="调用图像生成接口失败: " + str(e))

        image_url = ""

        if response.data and response.data[0]:
            image_url = response.data[0].url

        return image_url
