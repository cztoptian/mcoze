from typing import List
from pydantic import BaseModel


class Result(BaseModel):
    code: int  # 失败时错误码
    message: str  # 失败时返回错误信息
    request_id: str  # 请求码


class TaskResult(Result):
    task_id: str  # 任务ID


class GetVoiceListResultItem(BaseModel):
    voice: str  # 声音标识
    type: int  # 声音类型，10:公版声音， 20:高保真声音 V1，22:高保真声音 V2， 8:基础版声音 V2
    title: str  # 声音名称
    rate: str  # 语速
    volume: str  # 音量
    pitch: str  # 语调


class GetVoiceListResult(Result):
    data: List[GetVoiceListResultItem] = []  # 声音数组


class GetVoiceTaskResult(Result):
    status: int  # 状态， 1:等待中 2:处理中 3:完成 4:失败
    voice: str  # 声音标识
    demo_url: str  # 试听声音文件地址


class GetVideoTaskResult(Result):
    status: int  # 状态， 1:等待中 2:处理中 3:完成 4:失败
    video_Url: str  # 视频文件地址
    duration: int


class GetAvatarTaskResult(Result):
    status: int  # 状态， 1:等待中 2:处理中 3:完成 4:失败
    avatar: str  # 数字人标识


class GetAvatarListResultItem(BaseModel):
    avatar: str  # 数字人标识
    kind: int  # 1:数字人类型，2:公共数字人
    title: str  # 数字人名称


class GetAvatarListResult(Result):
    data: List[GetAvatarListResultItem] = []  # 数字人数组
