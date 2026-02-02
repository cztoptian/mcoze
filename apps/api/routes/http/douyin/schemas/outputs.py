from typing import List

import pytz
from pydantic import BaseModel
from datetime import datetime


class Statistics(BaseModel):
    recommend_count: int = 0
    comment_count: int = 0
    digg_count: int = 0
    admire_count: int = 0
    play_count: int = 0
    share_count: int = 0
    collect_count: int = 0


class Aweme(BaseModel):
    aweme_id: str
    desc: str
    caption: str
    create_time: datetime
    author_id: str  # author.sec_uid
    author_thumb: str
    video_tags: List[str] = []  # video_tag
    video_url: str
    cover_url: str
    video_duration: int = 0  # in milliseconds
    statistics: Statistics

    @staticmethod
    def from_json(data: dict):
        aweme_id = data.get("aweme_id", "")
        desc = data.get("desc", "")
        create_time = datetime.fromtimestamp(data.get("create_time", 0), tz=pytz.timezone("Asia/Shanghai"))
        caption = data.get("caption", "")
        author_id = data.get("author", {}).get("sec_uid", "")
        author_thumb = data.get("author", {}).get("avatar_thumb", {}).get("url_list", [""])[0]
        video_tags = [tag.get("tag_name", "") for tag in data.get("video_tags", [])]
        video_uri = data.get("video", {}).get("play_addr", {}).get("uri", "")
        video_url_list = data.get("video", {}).get("play_addr", {}).get("url_list", [])
        matched_video_urls = [url for url in video_url_list if video_uri in url]
        video_url = matched_video_urls[0] if matched_video_urls else video_url_list[-1] if video_url_list else ""
        video_duration = data.get("video", {}).get("duration", 0)
        cover_url = data.get("video", {}).get("cover", {}).get("url_list", [""])[-1]

        statistics = data.get("statistics", {})

        return Aweme(
            aweme_id=aweme_id,
            desc=desc,
            caption=caption,
            create_time=create_time,
            author_id=author_id,
            author_thumb=author_thumb,
            video_tags=video_tags,
            video_url=video_url,
            cover_url=cover_url,
            video_duration=video_duration,
            statistics=Statistics(
                recommend_count=int(statistics.get("digg_count", 0)),
                comment_count=int(statistics.get("comment_count", 0)),
                digg_count=int(statistics.get("digg_count", 0)),
                admire_count=int(statistics.get("admire_count", 0)),
                play_count=int(statistics.get("play_count", 0)),
                share_count=int(statistics.get("share_count", 0)),
                collect_count=int(statistics.get("collect_count", 0)),
            ),
        )


class Comment(BaseModel):
    text: str
    aweme_id: str
    create_time: datetime
    digg_count: int = 0
    user_name: str
    user_avatar: str
    user_sec_uid: str

    @staticmethod
    def from_json(data: dict):
        aweme_id = data.get("aweme_id", "")
        text = data.get("text", "")
        create_time = datetime.fromtimestamp(data.get("create_time", 0), tz=pytz.timezone("Asia/Shanghai"))
        digg_count = int(data.get("digg_count", 0))
        user_info = data.get("user", {})
        user_name = user_info.get("nickname", "")
        user_avatar = user_info.get("avatar_thumb", {}).get("url_list", [""])[-1]
        user_sec_uid = user_info.get("sec_uid", "")

        return Comment(
            aweme_id=aweme_id,
            text=text,
            create_time=create_time,
            digg_count=digg_count,
            user_name=user_name,
            user_avatar=user_avatar,
            user_sec_uid=user_sec_uid,
        )
