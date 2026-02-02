from sqlalchemy import Integer, String, Column, FLOAT

from apps.db.base import workflow_db
from apps.db.db_tools import DBTools
from apps.db.models.base import BaseModel


class Knowledge(workflow_db.Base, BaseModel, DBTools):
    __tablename__ = "knowledge"
    id = Column(Integer, primary_key=True)
    user_id = Column(String(255), nullable=False, comment="用户ID")
    knowledge_name = Column(String(255), nullable=False, comment="知识库名称")
    knowledge_vector_id = Column(String(255), nullable=False, comment="向量知识库ID")


class KnowledgeContent(workflow_db.Base, BaseModel, DBTools):
    __tablename__ = "knowledge_content"
    id = Column(Integer, primary_key=True)
    user_id = Column(String(255), nullable=False, comment="用户ID")
    knowledge_id = Column(Integer, nullable=False, comment="知识库ID")
    knowledge_vector_id = Column(String(255), nullable=False, comment="向量知识库ID")
    knowledge_content = Column(String(4096), nullable=False, comment="知识库内容")
    content_id = Column(String(255), nullable=False, comment="内容向量ID")
