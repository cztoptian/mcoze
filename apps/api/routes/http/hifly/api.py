import asyncio
import time
from typing import Annotated, Literal, Dict
import httpx, aiofiles
from pydantic import BaseModel
from fastapi import Query
from uuid import uuid4

from .dtos.result import Result, GetVoiceListResult, TaskResult, GetVoiceTaskResult, GetVideoTaskResult, \
    GetAvatarTaskResult, GetAvatarListResult
from .exceptions.exception import HiflyException
from .dtos.request import CreateByImageRequestDto, CreateByTTSRequestDto, CreateVoiceRequestDto, EditVoiceRequestDto, \
    CreateVideoByAudioRequestDto, CreateAudioByTTSRequestDto,  SimpleCreateByAudioRequestDto, \
    SimpleCreateByTTSRequestDto, CreateAvatarByVideoRequestDto


# from apps.core.config import HIFLY_TOKEN  # 飞影数字人Token

# img_url = "https://p3-bot-workflow-sign.byteimg.com/tos-cn-i-mdko3gqilj/1842c0481e8f43e4a713f630d3d7ebcd.png~tplv-mdko3gqilj-image.image?rk3s=81d4c505&x-expires=1796380023&x-signature=b6Hau8pMRAymuoG04l%2FedEHDjZc%3D"
# audio_url = "https://p9-bot-workflow-sign.byteimg.com/tos-cn-i-mdko3gqilj/57e231534b164c53be1c6bcaec6cbf91.mp3~tplv-mdko3gqilj-image.image?rk3s=81d4c505&x-expires=1796380066&x-signature=70JMjVVhtpkC3wzSAOucQdE4dFA%3D&x-wf-file_name=%E6%8F%90%E5%8F%96%E7%9A%84%E9%9F%B3%E9%A2%91.mp3"
# video_url = "https://p9-bot-workflow-sign.byteimg.com/tos-cn-i-mdko3gqilj/08cd29221b334fc7a711d59301f20790.mp4~tplv-mdko3gqilj-image.image?rk3s=81d4c505&x-expires=1796380126&x-signature=j1eTrd7sYlGjM7jo7a7hPBZ4rIA%3D&x-wf-file_name=%E8%A7%86%E9%A2%91.mp4"

class SimpleCreateVideoByAudioParams(BaseModel):
    avatar:str | None = None
    audio_url:str | None = None
    aigc_flag:int = 0
    task_id:str | None = None
    end:bool = False
    type:Literal["audio","tts"] = "audio"
    voice_id:str | None = None
    text:str | None = None



class HiflyAPI:

    create_video_by_audio_task_list:Dict[str,SimpleCreateVideoByAudioParams] = {}

    def __init__(self):
        # self.headers = {
        #     "Authorization": f"Bearer {HIFLY_TOKEN}"
        # }
        self.name = "HiflyAPI"
        pass

    async def get(self, url: str, headers:dict,params: dict | None = None):
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            data = response.json()
            self.handler_exception(data)
            return data

    async def post(self, url: str,headers:dict, data: BaseModel | dict):
        json_data = data
        if isinstance(data, BaseModel):
            json_data = data.model_dump(exclude_none=True)

        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=json_data)
            data = response.json()
            self.handler_exception(data)
            return data

    def handler_exception(self, result: dict):
        code = result.get('code', 0)
        message = result.get('message', '')
        if code != 0:
            raise HiflyException(statue_code=500, code=code, message=message)

    async def simple_create_by_audio(self,token:str,dto:SimpleCreateByAudioRequestDto):
        create_avatar_by_video_dto = CreateAvatarByVideoRequestDto(
            title="未命名",
            video_url=dto.video_url,
            aigc_flag=dto.aigc_flag
        )
        # 创建数字人
        create_avatar_by_video_result = await self.create_avatar_by_video(token,create_avatar_by_video_dto)

        task_id = str(uuid4())

        self.create_video_by_audio_task_list[task_id] = SimpleCreateVideoByAudioParams(
            avatar=None,
            audio_url=dto.audio_url,
            aigc_flag=dto.aigc_flag,
            task_id=create_avatar_by_video_result.task_id,
            end=False,
            type="audio"
        )

        return {"task_id":task_id}



    async def simple_create_by_tts(self,token:str,dto:SimpleCreateByTTSRequestDto):
        create_avatar_by_video_dto = CreateAvatarByVideoRequestDto(
            title="未命名",
            video_url=dto.video_url,
            aigc_flag=dto.aigc_flag
        )
        # 创建数字人
        create_avatar_by_video_result = await self.create_avatar_by_video(token, create_avatar_by_video_dto)
        task_id = str(uuid4())


        self.create_video_by_audio_task_list[task_id] = SimpleCreateVideoByAudioParams(
            avatar=None,
            text=dto.text,
            voice_id=dto.voice_id,
            aigc_flag=dto.aigc_flag,
            task_id=create_avatar_by_video_result.task_id,
            end=False,
            type="tts"
        )

        return {"task_id": task_id}

    async def simple_get_video_task(self, token: str, task_id: str):
        video_task_status = self.create_video_by_audio_task_list.get(task_id)
        if not video_task_status:
            raise HiflyException(code=404, message="任务不存在。")

        print("create_video_by_audio_task_list:",self.create_video_by_audio_task_list)

        if not video_task_status.avatar:
            # 获取数字人任务状态
            avatar_task_result = await self.get_avatar_task(token,video_task_status.task_id)
            if avatar_task_result.status == 3:
                video_task_status.avatar= avatar_task_result.avatar
                # print("数字人创建完成:",avatar_task_result.avatar)
            elif avatar_task_result.status == 4:
                raise HiflyException(code=500, message="创建数字人失败。")
            return {"status":2,"message":"数字人创建中","video_url":""}

        if video_task_status.type == "audio":
            return await self.simple_get_video_by_audio_task(token,task_id,video_task_status)

        if video_task_status.type == "tts":
            return await self.simple_get_video_by_tts_task(token,task_id,video_task_status)

        return {"status": 2, "message": "视频创建中", "video_url": ""}

    async def simple_get_video_by_audio_task(self, token:str,task_id: str,video_task_status:SimpleCreateVideoByAudioParams):

        if not video_task_status.end:
            # 创建视频任务
            create_video_by_audio_dto = CreateVideoByAudioRequestDto(
                title="未命名",
                audio=video_task_status.audio_url,
                avatar=video_task_status.avatar,
                aigc_flag=video_task_status.aigc_flag
            )
            create_video_by_audio_result = await self.create_by_audio(token,create_video_by_audio_dto)
            video_task_status.task_id = create_video_by_audio_result.task_id
            video_task_status.end = True
            print("AUDIO视频创建任务已创建:",create_video_by_audio_result.task_id)
            return {"status":2,"message":"视频创建中","video_url":""}

        create_video_status = await self.get_video_task(token,video_task_status.task_id)
        if create_video_status.status == 3:
            # print("视频创建完成:",create_video_status.video_Url)
            print("任务列表：：：",self.create_video_by_audio_task_list)
            self.create_video_by_audio_task_list.pop(task_id)
            return {"status":3,"message":"视频创建完成","video_url":create_video_status.video_Url}
        elif create_video_status.status ==4:
            raise HiflyException(code=500, message="创建视频失败。")

        # print("视频创建中:....")
        return {"status": 2, "message": "视频创建中", "video_url": ""}


    async def simple_get_video_by_tts_task(self, token:str,task_id: str,video_task_status:SimpleCreateVideoByAudioParams):

        if not video_task_status.end:
            # 创建视频任务
            create_video_by_tts_dto = CreateByTTSRequestDto(
                title="未命名",
                text=video_task_status.text,
                voice=video_task_status.voice_id,
                avatar=video_task_status.avatar,
                aigc_flag=video_task_status.aigc_flag
            )

            create_video_by_audio_result = await self.create_by_tts(token,create_video_by_tts_dto)
            video_task_status.task_id = create_video_by_audio_result.task_id
            video_task_status.end = True
            print("TTS视频创建任务已创建:",create_video_by_audio_result.task_id)
            return {"status":2,"message":"视频创建中","video_url":""}

        create_video_status = await self.get_video_task(token,video_task_status.task_id)
        print("TTS获取视频状态create_video_status:",create_video_status)
        if create_video_status.status == 3:
            # print("视频创建完成:",create_video_status.video_Url)
            print("任务列表：：：", self.create_video_by_audio_task_list)
            self.create_video_by_audio_task_list.pop(task_id)
            return {"status":3,"message":"视频创建完成","video_url":create_video_status.video_Url}
        elif create_video_status.status ==4:
            raise HiflyException(code=500, message="创建视频失败。")

        # print("视频创建中:....")
        return {"status": 2, "message": "视频创建中", "video_url": ""}

    # 创建声音
    async def create_voice(self,token:str, dto: CreateVoiceRequestDto) -> TaskResult:

        url = "https://hfw-api.hifly.cc/api/v2/hifly/voice/create"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        payload = {
            "title": dto.title,
            "voice_type": dto.voice_type,
            "audio_url": dto.audio
        }
        try:
            response = await self.post(url, headers=headers,data=payload)
            result = TaskResult(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"创建声音失败。")

    # 修改声音的参数
    async def edit_voice(self,token:str, dto: EditVoiceRequestDto) -> Result:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/voice/edit"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = await self.post(url, headers=headers,data=dto)
            result = Result(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"编辑声音失败。")

    # 查询声音列表
    async def list_voice(self,token:str, page: Annotated[int, Query(description="当前页，默认 1")] = 1,
                         size: Annotated[int, Query(description="每页数量，默认 20，最大 300")] = 20,
                         kind: Annotated[int, Query(
                             description="声音分类，1:自己克隆的，2:公共声音，默认 1")] = 1) -> GetVoiceListResult:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/voice/list"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        params = {
            "page": page,
            "size": size,
            "kind": kind
        }
        try:
            response = await  self.get(url, headers=headers,params=params)

            result = GetVoiceListResult(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"查询声音列表失败。")

    # 获取创建声音任务状态
    async def get_voice_task(self, token:str,task_id: Annotated[str, Query(description="任务ID")]) -> GetVoiceTaskResult:
        url = f"https://hfw-api.hifly.cc/api/v2/hifly/voice/task?task_id={task_id}"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = await self.get(url,headers=headers)
            result = GetVoiceTaskResult(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"获取创建声音任务状态失败。")

    # 视频创作 声音驱动
    async def create_by_audio(self, token:str,dto: CreateVideoByAudioRequestDto) -> TaskResult:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/video/create_by_audio"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        payload = {
            "title": dto.title,
            "audio_url": dto.audio,
            "avatar": dto.avatar,
            "aigc_flag": dto.aigc_flag
        }
        try:
            response = await self.post(url, headers=headers,data=payload)
            result = TaskResult(**response)

            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"视频创作（声音驱动）失败。")

    # 视频创作（文本驱动）
    async def create_by_tts(self, token:str,dto: CreateByTTSRequestDto) -> TaskResult:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/video/create_by_tts"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            data = await self.post(url, headers=headers,data=dto)
            result = TaskResult(**data)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"视频创作（文本驱动）失败。")

    # 音频创作
    async def create_audio_by_tts(self, token:str,dto: CreateAudioByTTSRequestDto) -> TaskResult:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/audio/create_by_tts"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = await self.post(url, headers=headers,data=dto)
            result = TaskResult(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"音频创作失败。")

    # 查看创作任务状态
    async def get_video_task(self, token:str,task_id: str) -> GetVideoTaskResult:
        url = f"https://hfw-api.hifly.cc/api/v2/hifly/video/task?task_id={task_id}"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = await self.get(url,headers=headers)
            result = GetVideoTaskResult(**response)

            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"查看创作任务状态失败。")

    # 创建视频数字人
    async def create_avatar_by_video(self, token:str,dto: CreateAvatarByVideoRequestDto) -> TaskResult:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/avatar/create_by_video"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = await self.post(url, headers=headers,data=dto)
            result = TaskResult(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"创建视频数字人失败。")

    # 创建图片数字人
    def create_avatar_by_image(self, token,str,dto: CreateByImageRequestDto):
        url = "https://hfw-api.hifly.cc/api/v2/hifly/avatar/create_by_image"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = self.post(url, headers=headers,data=dto)
            return response
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"创建图片数字人失败。")

    # 查询公共数字人
    async def avatar_list(self, token:str,page: Annotated[int, Query(description="当前页，默认 1")] = 1,
                          size: Annotated[int, Query(description="每页数量，默认 20，最大 300")] = 20,
                          kind: Annotated[int, Query(
                              description="数字人分类，2:公共数字人，默认 2")] = 2) -> GetAvatarListResult:
        url = "https://hfw-api.hifly.cc/api/v2/hifly/avatar/list"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        params = {
            "page": page,
            "size": size,
            "kind": kind
        }
        try:
            response = await self.get(url, headers=headers,params=params)
            result = GetAvatarListResult(**response)
            return result
        except HiflyException as exc:
            raise exc
        except Exception as e:
            raise HiflyException(code=500, message=f"查询公共数字人失败。")

    # 查询数字人任务状态
    async def get_avatar_task(self,token:str, task_id: str) -> GetAvatarTaskResult:
        url = f"https://hfw-api.hifly.cc/api/v2/hifly/avatar/task?task_id={task_id}"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        try:
            response = await self.get(url,headers=headers)
            result = GetAvatarTaskResult(**response)

            return result
        except HiflyException as exc:
            print("HiflyException:", exc)
            raise exc
        # except Exception as e:
        #     raise HiflyException(code=500, message=f"获取创建声音任务状态。")

    # 获取上传文件地址
    async def create_upload_url(self, token:str,file_extension: str):
        url = "https://hfw-api.hifly.cc/api/v2/hifly/tool/create_upload_url"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        payload = {
            "file_extension": file_extension
        }

        response = await  self.post(url, headers=headers,data=payload)
        print(response)
        return response

    # 上传文件
    async def upload_file(self, upload_url: str):
        content_type = "video/mp4"
        file_path = "assets/video.mp4"

        headers = {
            "Content-Type": content_type
        }

        async with aiofiles.open(file_path, "rb") as file, httpx.AsyncClient() as client:
            try:
                response = await client.put(upload_url, headers=headers, data=file)
                if response.status_code != 200:
                    raise HiflyException(message="文件上传失败")
            except Exception as e:
                raise HiflyException(message="文件上传失败")

    def create_video_by_voice_params(self,voice_id:str,text:str,audio_url):
        
        pass