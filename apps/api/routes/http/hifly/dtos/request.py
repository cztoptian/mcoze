from pydantic import BaseModel, Field


class CreateByImageRequestDto(BaseModel):
    title: str = "未命名"  # 名称，默认"未命名"
    image_url: str | None = None  # 图片 URL 地址，与 file_id 二选一必填
    model: int = 2  # 模型类型， 1:视频 2.0， 2:视频 2.1，默认 2
    aigc_flag: int = 0  # 是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0


class CreateByTTSRequestDto(BaseModel):
    voice: str
    text: str
    avatar: str
    title: str = "未命名"
    st_show: int =0 # 是否显示字幕，1:显示，0:不显示，默认不显示
    st_font_name: str | None = Field(default=None,
                                     description="字体")  # 字体，如抖音美好体、荆南波波黑、Alimama FangYuanTi VF、云峰飞云体、三极泼墨体、快看世界体等，登陆飞影查看更多
    st_font_size: int = 100  # 字号，默认 100
    st_primary_color: str | None = None # 文字颜色，格式：#ff0000
    st_outline_color: str  | None = None # 文字描边颜色，格式：#ff0000
    st_width: int = 600  # 字幕区域宽度，默认 600
    st_height: int = 100  # 字幕区域高度，默认 100
    st_pos_x: int = 60  # 字幕区域左上角的 X 坐标，默认 60
    st_pos_y: int = 900  # 字幕区域左上角的 Y 坐标，默认 900
    aigc_flag: int = 0  # 是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0


class CreateVoiceRequestDto(BaseModel):
    title: str = Field(description="声音名称")  # 声音名称，必填，不超过 20 个字
    voice_type: int = Field(default=8, description="声音类型")  # 声音类型，必填，8:声音克隆基础版 v2，目前只支持 8
    audio: str = Field(default="声音文件 URL")  # 声音文件 URL，支持 mp3、m4a、wav 格式，20M 以内，时长范围 5 秒～ 3 分钟。或 file_id


class EditVoiceRequestDto(BaseModel):
    voice: str = Field(description="声音标识，必填")
    rate: str = Field(default="1.0", description="语速，必填，值为 0.5 和 2.0 之间，默认 1.0，字符串格式")
    volume: str = Field(default="1.0", description="音量，必填，值为 0.1 和 2.0 之间，默认 1.0，字符串格式")
    pitch: str | None = Field(default="1.0", description="语调，必填，值为 0.1 和 2.0 之间，默认 1.0，字符串格式")


class CreateVideoByAudioRequestDto(BaseModel):
    audio: str = Field(
        description="音频文件 URL，必填，支持 mp3、m4a、wav 格式，100M 以内，时长范围 5 秒～ 30 分钟。或 file_id")
    avatar: str = Field(description="数字人标识，必填")
    title: str = Field(default="未命名", description="名称，默认'未命名'，不超过20字。")
    aigc_flag: int = Field(default=0, description="是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0")


class CreateAudioByTTSRequestDto(BaseModel):
    voice: str = Field(description="声音标识，必填，参考创建声音 ,或通过声音列表 获取声音")
    text: str = Field(description="文本内容，必填，不超过 10000 字，不支持 html 标签", max_length=10000)
    title: str = Field(default="未命名", description="作品名称，不超过 20 个字。", max_length=20)
    aigc_flag: int = Field(default=0, description="是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0")


class CreateAvatarByVideoRequestDto(BaseModel):
    title: str = Field(default="未命名", description="名称")
    video_url: str = Field(default=None, max_length=500,
                           description="视频 URL 地址，与 file_id 二选一必填，支持 mp4、mov 格式且使用 h264 编码，500MB 以内，分辨率范围 360p ～ 4K，时长范围 5 秒～ 30 分钟。注意：相同 URL 视为同一个数字人。 字符长度不超过 500")
    aigc_flag: int = Field(default=0, description="是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0")

class SimpleCreateByAudioRequestDto(BaseModel):
    audio_url: str = Field(description="音频文件 URL，支持 mp3、m4a、wav 格式，100M 以内，时长范围 5 秒～ 30 分钟。或 file_id")
    video_url: str = Field(description="视频文件 URL，支持 mp4、mov 格式且使用 h264 编码，20MB 以内，分辨率范围 360p ～ 4K，时长范围 5 秒～ 30 分钟。注意：相同 URL 视为同一个数字人。 字符长度不超过 500")
    aigc_flag: int = Field(default=0, description="是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0")

class SimpleCreateByTTSRequestDto(BaseModel):
    voice_id: str = Field(description="声音标识，必填，参考创建声音 ,或通过声音列表 获取声音")
    text: str = Field(description="文本内容，必填，不超过 10000 字，不支持 html 标签", max_length=10000)
    video_url: str = Field(description="视频文件 URL，支持 mp4、mov 格式且使用 h264 编码，20MB 以内，分辨率范围 360p ～ 4K，时长范围 5 秒～ 30 分钟。注意：相同 URL 视为同一个数字人。 字符长度不超过 500")
    aigc_flag: int = Field(default=0, description="是否开启 AIGC 水印，0：跟随个人中心设置，1：开启，2：关闭，默认 0")