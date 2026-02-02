from pydantic import BaseModel, Field


class CreateFileInput(BaseModel):
    title: str = Field(description="文件标题")
    suffix: str = Field(default="txt", description="文件后缀")
    content: str = Field(description="文件内容")


class UploadFileInput(BaseModel):
    key: str = Field(description="文件标题")
    file_path: str = Field(description="文件路径")
