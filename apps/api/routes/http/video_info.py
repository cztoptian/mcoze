import asyncio
import re
import json
from urllib.parse import urlparse, parse_qs

import requests

from apps.api.routes.custome_route import new_router

router = new_router()


def get_video_id(text_or_url):
    try:
        # 1.提取视频地址
        #    格式1：4.66 B@t.EH 08/24 VYM:/ 有些私活真裁员降薪  https://v.douyin.com/i5WJFJWv/ 复制
        #    格式2：https://www.douyin.com/user/self?from_tab_name=main&modal_id=7452662497322077490
        #    格式3：https://www.douyin.com/video/7452662497322077490?modeFrom=userPost&secUid=MS4wLjABAAAACdnpzvOcEtvmZ8h9
        match_list = re.findall(r'https://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
                                text_or_url)
        if not match_list:
            return False, "短视频地址格式错误"
        video_url = match_list[0]

        # 2.处理 短连接
        if video_url.startswith("https://v.douyin.com"):
            res = requests.get(video_url, allow_redirects=False)
            video_url = res.headers["Location"]

        parsed_url = urlparse(video_url)
        query_params = parse_qs(parsed_url.query)

        # 3.地址GET参数处的modal_id读取
        modal_id_list = query_params.get("modal_id")
        if modal_id_list:
            video_id = modal_id_list[0]
        else:
            path_list = parsed_url.path.strip("/").split("/")
            video_id = path_list[-1]

        return True, video_id
    except Exception as e:
        return False, "短视频ID提取失败"


def get_video_info(video_id):
    try:
        # 拼接生成m端地址
        res = requests.get(
            url=f"https://m.douyin.com/share/video/{video_id}",
            headers={
                "user-agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
            }
        )

        # 正则提取 视频字典信息
        match_list = re.findall("window._ROUTER_DATA = (.*)</script>", res.text)
        data_dict = json.loads(match_list[0])
        video_info = data_dict['loaderData']["video_(id)/page"]["videoInfoRes"]['item_list'][0]
        # 视频信息
        nickname = video_info["author"]['nickname']
        digg_count = video_info["statistics"]['digg_count']
        comment_count = video_info["statistics"]['comment_count']
        desc = video_info["desc"]
        video_url = video_info["video"]['play_addr']["url_list"][0]

        return True, (nickname, desc, video_url, digg_count, comment_count)
    except Exception as e:
        return False, "视频信息提取失败"


def handler(douyin_url):
    if not douyin_url.startswith("http"):
        douyin_url = re.search("https?://[^\\s]+", douyin_url).group()
    # 1.获取短视频ID
    status, video_id = get_video_id(douyin_url)
    # args.logger.info(video_id)
    if not status:
        return {"status": False, "error": video_id}

    # 2.获取视频信息（标题、作者、视频地址）
    status, video_info = get_video_info(video_id)
    if not status:
        return {"status": False, "error": str(video_info)}
    nickname, desc, video_url, digg_count, comment_count = video_info

    # 3.视频地址转换
    #   https://aweme.snssdk.com/aweme/v1/playwm/?video_id=v0300f
    #   https://aweme.snssdk.com/aweme/v1/play/?video_id=v0300f
    video_url = video_url.replace("playwm", "play")
    return {
        "video_url": video_url
    }


@router.get("/", name="获取抖音视频信息")
async def get_ocr_output(query: str):
    res = await asyncio.to_thread(handler, query)
    return res
