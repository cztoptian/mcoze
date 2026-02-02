from pydantic import BaseModel

from apps.schemas.page import PaginationSchema


class SearchKnowledge(BaseModel):
    qs: str
    collection_names: list = []
    limit: int = 3
    distance: float = 0.5


class QueryKnowledge(PaginationSchema):
    knowledge_name: str


class CreateKnowledge(BaseModel):
    knowledge_name: str


class UpdateKnowledge(BaseModel):
    knowledge_origin_name: str
    knowledge_new_name: str


class CreateKnowledgeSet(BaseModel):
    knowledge_name: str
    knowledge_content: str


class UpdateKnowledgeSet(BaseModel):
    knowledge_origin_content: str
    knowledge_new_content: str


class DeleteKnowledgeSet(BaseModel):
    knowledge_content: str
