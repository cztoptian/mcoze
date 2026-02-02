from pydantic import BaseModel


class PaginationSchema(BaseModel):
    page_size: int = 10
    page_index: int = 1
