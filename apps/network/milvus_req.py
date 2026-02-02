import json
import urllib.parse

from apps.core.config import VECTOR_DB_SERVER_URL
from apps.utils.async_http import async_post


class VectorDBRequest(object):

    @classmethod
    async def create_collection(cls, collection_name: str):
        res = await async_post(urllib.parse.urljoin(VECTOR_DB_SERVER_URL, "/api/knowledge/create_collection"), json={
            "collection_name": collection_name,
        })
        return json.loads(res)

    @classmethod
    async def delete_collection(cls, collection_name: str):
        res = await async_post(urllib.parse.urljoin(VECTOR_DB_SERVER_URL, "/api/knowledge/delete_collection"), json={
            "collection_name": collection_name,
        })
        return json.loads(res)

    @classmethod
    async def insert_knowledge_set(cls, collection_name: str, knowledge: str, content_id: str):
        res = await async_post(urllib.parse.urljoin(VECTOR_DB_SERVER_URL, "/api/knowledge/add_knowledge"), json={
            "id": content_id,
            "collection_name": collection_name,
            "knowledge": knowledge,
        })
        return json.loads(res)

    @classmethod
    async def update_knowledge_set(cls, collection_name: str, knowledge: str, content_id: str):
        # 更新为先删除后添加
        await cls.delete_knowledge_set(collection_name, content_id)
        return await cls.insert_knowledge_set(collection_name, knowledge, content_id)

    @classmethod
    async def delete_knowledge_set(cls, collection_name: str, content_id: str):
        res = await async_post(urllib.parse.urljoin(VECTOR_DB_SERVER_URL, "/api/knowledge/delete_knowledge"), json={
            "ids": [content_id],
            "collection_name": collection_name,
        })
        return json.loads(res)

    @classmethod
    async def search_knowledge_set(cls, qs: str, collection_name_list: list, limit: int = 3, distance: float = 0.5):
        res = await async_post(urllib.parse.urljoin(VECTOR_DB_SERVER_URL, "/api/knowledge/search_knowledge"), json={
            "qs": qs,
            "limit": limit,
            "distance": distance,
            "collection_name_list": collection_name_list
        })
        return json.loads(res)
