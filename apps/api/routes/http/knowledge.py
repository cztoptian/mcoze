import time
import uuid

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.routes.custome_route import new_router
from apps.core.config import USER_ID, USER_MAX_KNOWLEDGE_COUNT
from apps.db import workflow_db
from apps.db.models.knowledge import Knowledge, KnowledgeContent
from apps.network.milvus_req import VectorDBRequest
from apps.schemas.base import ErrorResponse, SuccessResponse
from apps.schemas.knowledge import CreateKnowledge, UpdateKnowledge, CreateKnowledgeSet, UpdateKnowledgeSet, \
    DeleteKnowledgeSet, SearchKnowledge, QueryKnowledge
from apps.schemas.page import PaginationSchema

router = new_router()


@router.post("/search", name="知识库检索")
async def search(request_body: SearchKnowledge, session: AsyncSession = Depends(workflow_db.async_session)):
    qs = request_body.qs
    collection_names = request_body.collection_names
    limit = request_body.limit
    distance = request_body.distance

    # 获取用户所有知识库向量数据库id
    query_list = [Knowledge.user_id == USER_ID]
    if collection_names:
        query_list.append(Knowledge.knowledge_name.in_(collection_names))
    _, knowledge_list = await Knowledge.get_data_list(session, query_list=query_list,
                                                      filed_list=['knowledge_vector_id'])
    knowledge_vector_id_list = [knowledge.get("knowledge_vector_id") for knowledge in knowledge_list]
    print(knowledge_vector_id_list)
    if not knowledge_vector_id_list:
        return ErrorResponse(message="用户知识库为空")

    # 知识库检索
    res = await VectorDBRequest.search_knowledge_set(qs, knowledge_vector_id_list, limit, distance)
    # print(res)
    data = res.get("data", {}).get("data", [])
    # print(data)
    # 对知识内容进行排序
    new_data = sorted(data, key=lambda x: x.get("distance", 0.0), reverse=True)[:limit]
    new_data_list = []
    for item in new_data:
        new_data_list.append({
            "content": item.get("text"),
            "distance": item.get("distance"),
        })
    return SuccessResponse(data={
        "knowledge_list": new_data_list,
        "count": len(new_data_list),
    })


@router.post("/create_know", name="创建知识库")
async def create_know(request_body: CreateKnowledge, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_name = request_body.knowledge_name
    has_knowledge = await Knowledge.get_one_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_name,
        Knowledge.user_id == USER_ID,
    ], filed_list=['id'])
    if has_knowledge and has_knowledge.get("id"):
        return ErrorResponse(message=f"{knowledge_name}知识库已存在")
    # 获取用户创建知识库数量
    knowledge_count, _ = await Knowledge.get_data_list(session, query_list=[
        Knowledge.user_id == USER_ID,
    ], filed_list=['id'], only_count=True)
    if knowledge_count > USER_MAX_KNOWLEDGE_COUNT:
        return ErrorResponse(message=f"知识库数量已达{USER_MAX_KNOWLEDGE_COUNT}上限")

    knowledge_vector_id = f"leafed_{int(time.time())}"
    # 创建知识库
    await Knowledge.add_data(session, data={
        "knowledge_name": knowledge_name,
        "knowledge_vector_id": knowledge_vector_id,
        "user_id": USER_ID,
    })
    # 创建知识库向量数据库集合
    res = await VectorDBRequest.create_collection(collection_name=knowledge_vector_id)
    print(res)
    return SuccessResponse()


@router.post("/update_know", name="修改知识库")
async def update_know(request_body: UpdateKnowledge, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_origin_name = request_body.knowledge_origin_name
    knowledge_new_name = request_body.knowledge_new_name
    has_knowledge = await Knowledge.get_one_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_origin_name,
        Knowledge.user_id == USER_ID,
    ], filed_list=['id'])
    if not has_knowledge or not has_knowledge.get("id"):
        return ErrorResponse(message=f"{knowledge_origin_name}知识库不存在")
    # 更新知识库
    await Knowledge.update_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_origin_name,
        Knowledge.user_id == USER_ID,
    ], data={
        "knowledge_name": knowledge_new_name,
    })
    return SuccessResponse()


@router.post("/delete_know", name="删除知识库")
async def delete_know(request_body: CreateKnowledge, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_name = request_body.knowledge_name
    has_knowledge = await Knowledge.get_one_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_name,
        Knowledge.user_id == USER_ID,
    ], filed_list=['id'])
    if not has_knowledge or not has_knowledge.get("id"):
        return ErrorResponse(message=f"{knowledge_name}知识库不存在")
    # 删除知识库
    await Knowledge.delete_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_name,
        Knowledge.user_id == USER_ID,
    ],real_delete=True)

    # 删除知识库向量数据库集合
    await VectorDBRequest.delete_collection(collection_name=knowledge_name)

    # 删除知识库关联的知识内容
    await KnowledgeContent.delete_data(session, query_list=[
        KnowledgeContent.knowledge_id == has_knowledge.get("id"),
        KnowledgeContent.user_id == USER_ID,
    ],real_delete=True)

    return SuccessResponse()


@router.post("/get_know_names", name="知识库分页获取")
async def get_know_names(request_body: PaginationSchema, session: AsyncSession = Depends(workflow_db.async_session)):
    count, knowledge_names = await Knowledge.get_data_list(session, query_list=[
        Knowledge.user_id == USER_ID,
    ], filed_list=['knowledge_name'], page_index=request_body.page_index, page_size=request_body.page_size)
    knowledge_name_list = [item.get("knowledge_name") for item in knowledge_names]
    return SuccessResponse(
        data={
            "count": count,
            "knowledge_names": knowledge_name_list,
        }
    )


@router.post("/create_know_set", name="创建知识内容")
async def create_know_set(request_body: CreateKnowledgeSet, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_name = request_body.knowledge_name
    knowledge_content = request_body.knowledge_content
    has_knowledge = await Knowledge.get_one_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_name,
        Knowledge.user_id == USER_ID,
    ], filed_list=['id', "knowledge_vector_id"])
    if not has_knowledge or not has_knowledge.get("id"):
        return ErrorResponse(message=f"{knowledge_name}知识库不存在")
    knowledge_vector_id = has_knowledge.get("knowledge_vector_id")
    # 创建知识内容
    u_id = uuid.uuid4().hex
    await KnowledgeContent.add_data(session, data={
        "knowledge_content": knowledge_content,
        "knowledge_id": has_knowledge.get("id"),
        "knowledge_vector_id": knowledge_vector_id,
        "content_id": u_id,
        "user_id": USER_ID,
    })
    # 创建知识内容向量数据库
    res = await VectorDBRequest.insert_knowledge_set(
        collection_name=knowledge_vector_id,
        knowledge=knowledge_content,
        content_id=u_id,
    )
    print(res)
    return SuccessResponse()


@router.post("/update_know_set", name="修改知识内容")
async def update_know_set(request_body: UpdateKnowledgeSet, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_origin_content = request_body.knowledge_origin_content
    knowledge_new_content = request_body.knowledge_new_content
    # 获取知识向量id
    has_data = await KnowledgeContent.get_one_data(session, query_list=[
        KnowledgeContent.knowledge_content == knowledge_origin_content,
        KnowledgeContent.user_id == USER_ID,
    ], filed_list=["id", "knowledge_vector_id", "content_id"])
    if not has_data or not has_data.get("id"):
        return ErrorResponse(message=f"{knowledge_origin_content}知识内容不存在")
    knowledge_vector_id = has_data.get("knowledge_vector_id")
    content_id = has_data.get("content_id")
    # 更新知识内容
    await KnowledgeContent.update_data(session, query_list=[
        KnowledgeContent.id == has_data.get("id"),
    ], data={
        "knowledge_content": knowledge_new_content,
    })
    # 更新知识内容向量数据库
    res = await VectorDBRequest.update_knowledge_set(
        collection_name=knowledge_vector_id,
        knowledge=knowledge_new_content,
        content_id=content_id,
    )

    print(res)
    return SuccessResponse()


@router.post("/get_knowledge_list", name="知识库内容分页获取")
async def get_knowledge_list(request_body: QueryKnowledge, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_name = request_body.knowledge_name
    # 获取知识库ID
    has_knowledge = await Knowledge.get_one_data(session, query_list=[
        Knowledge.knowledge_name == knowledge_name,
        Knowledge.user_id == USER_ID,
    ], filed_list=['id', "knowledge_vector_id"])
    if not has_knowledge or not has_knowledge.get("id"):
        return ErrorResponse(message=f"{knowledge_name}知识库不存在")
    knowledge_id = has_knowledge.get("id")

    count, knowledge_list = await KnowledgeContent.get_data_list(session, query_list=[
        KnowledgeContent.user_id == USER_ID,
        KnowledgeContent.knowledge_id == knowledge_id,
    ], filed_list=['knowledge_content'], page_index=request_body.page_index,
                                                                 page_size=request_body.page_size,
                                                                 order_by=[KnowledgeContent.create_time.desc()])
    knowledge_list = [item.get("knowledge_content") for item in knowledge_list]
    return SuccessResponse(data={
        "knowledge_list": knowledge_list,
        "count": count,
    })


@router.post("/delete_know_set", name="删除知识内容")
async def delete_know_set(request_body: DeleteKnowledgeSet, session: AsyncSession = Depends(workflow_db.async_session)):
    knowledge_content = request_body.knowledge_content
    # 获取知识向量id
    has_data = await KnowledgeContent.get_one_data(session, query_list=[
        KnowledgeContent.knowledge_content == knowledge_content,
        KnowledgeContent.user_id == USER_ID,
    ], filed_list=["id", "knowledge_vector_id", "content_id"])
    if not has_data or not has_data.get("id"):
        return ErrorResponse(message=f"{knowledge_content}知识内容不存在")
    knowledge_vector_id = has_data.get("knowledge_vector_id")
    content_id = has_data.get("content_id")
    # 删除知识内容
    await KnowledgeContent.delete_data(session, query_list=[
        KnowledgeContent.id == has_data.get("id"),
    ],real_delete=True)
    # 删除知识内容向量数据库
    res = await VectorDBRequest.delete_knowledge_set(
        collection_name=knowledge_vector_id,
        content_id=content_id,
    )
    print(res)
    return SuccessResponse()
