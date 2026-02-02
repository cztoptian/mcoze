from apps.core.base import BaseAPI
from apps.utils.models import LLMModel
from .schemas import GenerateImageInput, GenerateImageResponse
from apps.utils.file import File, FileOps


class IAPI(BaseAPI):
    pass


class API(BaseAPI):
    async def generate_image(self, api_key: str, image_input: GenerateImageInput) -> GenerateImageResponse:
        image_url = await LLMModel.generate_image(api_key, image_input.prompt, images=image_input.images,
                                                  model=image_input.model, size=image_input.size,
                                                  stream=image_input.stream)

        return GenerateImageResponse(image_url=image_url)

    def read_file(self, url: str):
        return FileOps.extract_text(File(url=url))
