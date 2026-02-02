from typing import List

from pydantic import BaseModel
from .outputs import Comment, Aweme


class DouyinInput(BaseModel):
    cookie: str


class GetUserAllWorkInfoInput(DouyinInput):
    user_url: str


class GetWorkInfoInput(DouyinInput):
    url: str


class GetUserFavoriteInput(DouyinInput):
    sec_id: str
    max_cursor: int = 0
    count: int = 18


class GetAllCollectVideosInput(DouyinInput):
    pass


class GetWorkAllOutCommentInput(DouyinInput):
    url: str


class ParseCommentsInput(BaseModel):
    comments: List[Comment] = []


class PublishVideosInput(BaseModel):
    videos: List[Aweme] = []
