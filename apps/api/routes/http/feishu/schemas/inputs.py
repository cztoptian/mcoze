from pydantic import BaseModel, Field


class AddRecordsInput(BaseModel):
    access_token: str = Field(description="用户访问令牌")
    app_token: str
    table_id: str
    records: list[dict] | str
