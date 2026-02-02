import asyncio
import uuid
from typing import List
import httpx, json, re, requests
from fastapi import HTTPException
from httpx import QueryParams
from fastapi.encoders import jsonable_encoder

from apps.core.base import BaseAPI
from .builder.header import HeaderBuilder, HeaderType
from .builder.params import Params
from .builder.auth import DouyinAuth
from .schemas import GetAllCollectVideosInput, GetUserFavoriteInput, GetWorkInfoInput, GetUserAllWorkInfoInput, Aweme, \
    Comment, GetWorkAllOutCommentInput, ParseCommentsInput, PublishVideosInput
from .settings import settings
from apps.core.settings import settings as app_settings


class API(BaseAPI):
    douyin_url = 'https://www.douyin.com'
    cache_namespace = "douyin"
    cache_videos_key = "videos"
    cache_video_key = "video"

    def get_videos_cache_key(self, user_id: str) -> str:
        return f"{self.cache_videos_key}:{user_id}"

    def get_video_cache_key(self, aweme_id: str) -> str:
        return f"{self.cache_video_key}:{aweme_id}"

    async def get_user_all_work_info(self, dto: GetUserAllWorkInfoInput):
        """
        获取用户全部作品信息.
        :param auth: DouyinAuth object.
        :param user_url: 用户主页URL.
        :return: 全部作品信息.
        """

        max_cursor = "0"
        work_list = []

        user_id = dto.user_url.split("/")[-1].split("?")[0]
        cached_data = await self.cache.hget(self.cache_namespace, self.get_videos_cache_key(user_id), json_decode=True)
        if cached_data:
            return {"aweme_list": cached_data}

        while True:
            res_json = await self.get_user_work_info(dto.cookie, dto.user_url, max_cursor)
            if "aweme_list" not in res_json.keys():
                break
            works = res_json["aweme_list"]
            max_cursor = str(res_json["max_cursor"])
            aweme_list = [Aweme.from_json(work) for work in works]
            work_list.extend(aweme_list)
            if res_json["has_more"] != 1:
                break

        await self.cache.hset_ex(self.cache_namespace, self.get_videos_cache_key(user_id), jsonable_encoder(work_list),
                                 settings.videos_cache_expire_seconds)

        return {"aweme_list": work_list}

    async def get_user_work_info(self, cookie: str, user_url: str, max_cursor):
        """
        获取用户作品信息.
        :param auth: DouyinAuth object.
        :param user_url:  用户主页URL.
        :param max_cursor:  上一次请求的max_cursor.
        :return:
        """

        auth = DouyinAuth()
        auth.perepare_auth(cookieStr=cookie)
        api = f"/aweme/v1/web/aweme/post/"
        user_id = user_url.split("/")[-1].split("?")[0]
        headers = HeaderBuilder().build(HeaderType.GET)
        headers.set_referer(user_url)
        params = Params()
        params.add_param("device_platform", 'webapp')
        params.add_param("aid", '6383')
        params.add_param("channel", 'channel_pc_web')
        params.add_param("sec_user_id", user_id)
        params.add_param("max_cursor", max_cursor)
        params.add_param("locate_query", 'false')
        params.add_param("show_live_replay_strategy", '1')
        params.add_param("need_time_list", '1' if max_cursor == '0' else '0')
        params.add_param("time_list_query", '0')
        params.add_param("whale_cut_token", '')
        params.add_param("cut_version", '1')
        params.add_param("count", '18')
        params.add_param("publish_video_strategy_type", '2')
        params.add_param("update_version_code", '170400')
        params.add_param("pc_client_type", '1')
        params.add_param("version_code", '290100')
        params.add_param("version_name", '29.1.0')
        params.add_param("cookie_enabled", 'true')
        params.add_param("screen_width", '1707')
        params.add_param("screen_height", '960')
        params.add_param("browser_language", 'zh-CN')
        params.add_param("browser_platform", 'Win32')
        params.add_param("browser_name", 'Edge')
        params.add_param("browser_version", '125.0.0.0')
        params.add_param("browser_online", 'true')
        params.add_param("engine_name", 'Blink')
        params.add_param("engine_version", '125.0.0.0')
        params.add_param("os_name", 'Windows')
        params.add_param("os_version", '10')
        params.add_param("cpu_core_num", '32')
        params.add_param("device_memory", '8')
        params.add_param("platform", 'PC')
        params.add_param("downlink", '10')
        params.add_param("effective_type", '4g')
        params.add_param("round_trip_time", '100')

        try:
            params.with_web_id(auth, user_url)
            params.add_param("verifyFp", auth.cookie['s_v_web_id'])
            params.add_param("fp", auth.cookie['s_v_web_id'])
            params.add_param("msToken",
                             auth.msToken)
            params.with_a_bogus()
        except Exception as e:
            raise HTTPException(status_code=500, detail="参数生成失败，请检查Cookie是否有效")

        resp = await self.http_get(f'{self.douyin_url}{api}', headers=headers.get(), cookies=auth.cookie,
                                   params=params.get())

        return resp

    async def get_work_info(self, dto: GetWorkInfoInput):
        """
        获取作品信息.
        :param auth: DouyinAuth object.
        :param url: 作品URL.
        :return: JSON.
        """
        auth = DouyinAuth()
        auth.perepare_auth(cookieStr=dto.cookie)
        api = f"/aweme/v1/web/aweme/detail/"
        if 'video' in dto.url:
            aweme_id = dto.url.split("/")[-1].split("?")[0]
        else:
            aweme_id = re.findall(r'modal_id=(\d+)', dto.url)[0]
        url = f'https://www.douyin.com/video/{aweme_id}'
        cache_data = await self.cache.hget(self.cache_namespace, self.get_video_cache_key(aweme_id), json_decode=True)
        if cache_data:
            return cache_data

        headers = HeaderBuilder().build(HeaderType.GET)
        headers.set_referer(url)
        params = Params()
        params.add_param("device_platform", "webapp")
        params.add_param("aid", "6383")
        params.add_param("channel", "channel_pc_web")
        params.add_param("aweme_id", aweme_id)
        params.add_param("update_version_code", "170400")
        params.add_param("pc_client_type", "1")
        params.add_param("version_code", "190500")
        params.add_param("version_name", "19.5.0")
        params.add_param("cookie_enabled", "true")
        params.add_param("screen_width", "1707")
        params.add_param("screen_height", "960")
        params.add_param("browser_language", "zh-CN")
        params.add_param("browser_platform", "Win32")
        params.add_param("browser_name", "Edge")
        params.add_param("browser_version", "125.0.0.0")
        params.add_param("browser_online", "true")
        params.add_param("engine_name", "Blink")
        params.add_param("engine_version", "125.0.0.0")
        params.add_param("os_name", "Windows")
        params.add_param("os_version", "10")
        params.add_param("cpu_core_num", "32")
        params.add_param("device_memory", "8")
        params.add_param("platform", "PC")
        params.add_param("downlink", "4.75")
        params.add_param("effective_type", "4g")
        params.add_param("round_trip_time", "150")
        params.with_web_id(auth, url)
        params.add_param("msToken", auth.msToken)
        params.with_a_bogus()
        params.add_param("verifyFp", auth.cookie['s_v_web_id'])
        params.add_param("fp", auth.cookie['s_v_web_id'])
        resp = await self.http_get(f'{API.douyin_url}{api}', headers=headers.get(), cookies=auth.cookie,
                                   params=params.get())

        aweme_list = resp.get("aweme_list", [])
        aweme_list = [Aweme.from_json(aweme) for aweme in aweme_list]

        await self.cache.hset(self.cache_namespace, self.get_video_cache_key(aweme_id), aweme_list)
        return aweme_list

    async def get_user_favorite(self, dto: GetUserFavoriteInput):
        """
                获取用户收藏.
                :param auth: DouyinAuth object.
                :param sec_id:  用户SECID.
                :param max_cursor:  翻页游标.
                :param num: 要获取的收藏数量.
                :return: JSON.
                """
        cache_aweme_list = await self.cache.hget(self.cache_namespace, f"favorite:{dto.sec_id}", json_decode=True)
        if cache_aweme_list:
            return {"aweme_list": cache_aweme_list}

        auth = DouyinAuth()
        auth.perepare_auth(cookieStr=dto.cookie)
        headers = HeaderBuilder.build(HeaderType.GET)
        refer = f"https://www.douyin.com/user/{dto.sec_id}?showTab=like"
        headers.set_referer(refer)
        params = Params()
        params.add_param("device_platform", 'webapp')
        params.add_param("aid", '6383')
        params.add_param("channel", 'channel_pc_web')
        params.add_param("sec_user_id", "MS4wLjABAAAA99bTJ_GOw3odYmsXOe7i7xuEv0iQf2X_Kg_VUyVP0U8")
        params.add_param("max_cursor", dto.max_cursor)
        params.add_param("min_cursor", '0')
        params.add_param("whale_cut_token", '')
        params.add_param("cut_version", '1')
        params.add_param("count", dto.count)
        params.add_param("publish_video_strategy_type", '2')
        params.add_param("update_version_code", '170400')
        params.add_param("pc_client_type", '1')
        params.add_param("version_code", '170400')
        params.add_param("version_name", '17.4.0')
        params.add_param("cookie_enabled", 'true')
        params.add_param("screen_width", '1707')
        params.add_param("screen_height", '960')
        params.add_param("browser_language", 'zh-CN')
        params.add_param("browser_platform", 'Win32')
        params.add_param("browser_name", 'Edge')
        params.add_param("browser_version", '125.0.0.0')
        params.add_param("browser_online", 'true')
        params.add_param("engine_name", 'Blink')
        params.add_param("engine_version", '125.0.0.0')
        params.add_param("os_name", 'Windows')
        params.add_param("os_version", '10')
        params.add_param("cpu_core_num", '32')
        params.add_param("device_memory", '8')
        params.add_param("platform", 'PC')
        params.add_param("downlink", '10')
        params.add_param("effective_type", '4g')
        params.add_param("round_trip_time", '100')
        try:
            params.with_web_id(auth=auth, url=refer)
            params.add_param("verifyFp", auth.cookie['s_v_web_id'])
            params.add_param("fp", auth.cookie['s_v_web_id'])
            params.add_param("msToken",
                             auth.msToken)
            params.with_a_bogus()
        except Exception as e:
            raise HTTPException(status_code=500, detail="参数生成失败，请检查Cookie是否有效")

        aweme_list = []
        n = 0
        while n < 3:
            response = await self.http_get('https://www-hj.douyin.com/aweme/v1/web/aweme/favorite/',
                                           params=params.get(),
                                           headers=headers.get(), cookies=auth.cookie)
            if "aweme_list" not in response.keys():
                break
            print(response["aweme_list"])
            aweme_list.extend(response['aweme_list'])

            if response["has_more"] != 1:
                break

            dto.max_cursor = int(response["max_cursor"])
            params.update_params({"max_cursor": dto.max_cursor})
            n += 1
            await  asyncio.sleep(2)
        aweme_list = [Aweme.from_json(aweme) for aweme in aweme_list]

        await self.cache.hset_ex(self.cache_namespace, f"favorite:{dto.sec_id}", jsonable_encoder(aweme_list),
                                 settings.favorites_cache_expire_seconds)

        return {"aweme_list": aweme_list}

    async def get_collect_videos(self, cookie: str, cursor: str):
        """
        获取我的收藏夹列表
        :param auth: DouyinAuth object.
        :return: JSON.
        """
        auth = DouyinAuth()
        auth.perepare_auth(cookieStr=cookie)
        api = "https://www-hj.douyin.com/aweme/v1/web/aweme/listcollection/"
        headers = HeaderBuilder().build(HeaderType.GET)
        refer = "https://www.douyin.com"
        headers.set_referer(refer)
        params = Params()
        params.add_param("device_platform", "webapp")
        params.add_param("aid", "6383")
        params.add_param("channel", "channel_pc_web")
        params.add_param("publish_video_strategy_type", "2")
        params.add_param("pc_client_type", "1")
        params.add_param("pc_libra_divert", "Mac")
        params.add_param("update_version_code", "170400")
        params.add_param("support_dash", "1")
        params.add_param("support_h265", "1")
        params.add_param("version_code", "170400")
        params.add_param("version_name", "17.4.0")
        params.add_param("cookie_enabled", "true")
        params.add_param("screen_width", "1707")
        params.add_param("screen_height", "960")
        params.add_param("browser_language", "zh-CN")
        params.add_param("browser_platform", "MacIntel")
        params.add_param("browser_name", "Chrome")
        params.add_param("browser_version", "144.0.0.0")
        params.add_param("browser_online", "true")
        params.add_param("engine_name", "Blink")
        params.add_param("engine_version", "144.0.0.0")
        params.add_param("os_name", "Max OS")
        params.add_param("os_version", "10.15.7")
        params.add_param("cpu_core_num", "10")
        params.add_param("device_memory", "8")
        params.add_param("platform", "PC")
        params.add_param("downlink", "10")
        params.add_param("effective_type", "4g")
        params.add_param("round_trip_time", "50")
        try:
            params.with_web_id(auth, refer)
            params.add_param("msToken", auth.msToken)
            params.with_a_bogus()
            params.add_param("verifyFp", auth.cookie['s_v_web_id'])
            params.add_param("fp", auth.cookie['s_v_web_id'])
        except Exception as e:
            raise HTTPException(status_code=500, detail="参数生成失败，请检查Cookie是否有效")
        data = {
            "count": 10,
            "cursor": cursor
        }
        headers = {
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7,zh-TW;q=0.6',
            'cache-control': 'no-cache',
            'content-type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'pragma': 'no-cache',
            'priority': 'u=1, i',
            'referer': 'https://www.douyin.com/',
            'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-site',
            'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
        }
        resp = await self.http_post(api, data=data, headers=headers,
                                    params=params.get(),
                                    cookies=auth.cookie)

        return resp

    async def get_all_collect_videos(self, dto: GetAllCollectVideosInput):
        """
        获取收藏夹内的所有视频
        :param auth: DouyinAuth object.
        :return: 全部视频信息.
        """

        cursor = "0"
        video_list = []
        n = 0
        while n < 2:
            res_json = await self.get_collect_videos(dto.cookie, cursor=cursor)

            if "aweme_list" not in res_json.keys():
                break
            videos = res_json["aweme_list"]
            cursor = str(res_json["cursor"])
            video_list.extend(videos)
            n += 1
            if res_json["has_more"] != 1:
                break
        aweme_list = [Aweme.from_json(video) for video in video_list]
        return {"aweme_list": aweme_list}

    async def get_work_all_out_comment(self, dto: GetWorkAllOutCommentInput):
        """
        获取作品全部一级评论.
        :param auth: DouyinAuth object.
        :param url: 作品URL.
        :return:
        """
        cursor = "0"
        comment_list = []
        auth = DouyinAuth()
        auth.perepare_auth(cookieStr=dto.cookie)

        if 'video' in dto.url:
            aweme_id = dto.url.split("/")[-1].split("?")[0]
        else:
            aweme_id = re.findall(r'modal_id=(\d+)', dto.url)[0]

        cache_comment_list = await self.cache.hget(self.cache_namespace, f"comments:{aweme_id}", json_decode=True)
        if cache_comment_list:
            print(cache_comment_list)
            return {"comment_list": cache_comment_list}

        n = 0
        while n < 3:
            res_json = await self.get_work_out_comment(auth, dto.url, cursor)
            n += 1
            comments = res_json["comments"]
            cursor = str(res_json["cursor"])
            if comments is None or len(comments) == 0:
                break
            comment_list.extend(comments)
            if res_json["has_more"] != 1:
                break
        comment_list = [Comment.from_json(comment) for comment in comment_list]

        await self.cache.hset_ex(self.cache_namespace, f"comments:{aweme_id}", jsonable_encoder(comment_list),
                                 settings.comments_cache_expire_seconds)

        return {"comment_list": comment_list}

    async def get_work_out_comment(self, auth: DouyinAuth, url: str, cursor: str = '0') -> dict:
        """
        获取作品的全部一级评论.
        :param auth: DouyinAuth object.
        :param url: 作品URL.
        :param cursor: 评论游标.
        :return: JSON.
        """
        api = f"/aweme/v1/web/comment/list/"
        if 'video' in url:
            aweme_id = url.split("/")[-1].split("?")[0]
        else:
            aweme_id = re.findall(r'modal_id=(\d+)', url)[0]
            url = f'https://www.douyin.com/video/{aweme_id}'
        headers = HeaderBuilder().build(HeaderType.GET)
        headers.set_referer(url)
        params = Params()
        params.add_param("device_platform", "webapp")
        params.add_param("aid", "6383")
        params.add_param("channel", "channel_pc_web")
        params.add_param("aweme_id", aweme_id)
        params.add_param("cursor", cursor)
        params.add_param("count", "5")
        params.add_param("item_type", "0")
        params.add_param("whale_cut_token", "")
        params.add_param("cut_version", "1")
        params.add_param("rcFT", "")
        params.add_param("update_version_code", "170400")
        params.add_param("pc_client_type", "1")
        params.add_param("version_code", "170400")
        params.add_param("version_name", "17.4.0")
        params.add_param("cookie_enabled", "true")
        params.add_param("screen_width", "1707")
        params.add_param("screen_height", "960")
        params.add_param("browser_language", "zh-CN")
        params.add_param("browser_platform", "Win32")
        params.add_param("browser_name", "Edge")
        params.add_param("browser_version", "125.0.0.0")
        params.add_param("browser_online", "true")
        params.add_param("engine_name", "Blink")
        params.add_param("engine_version", "125.0.0.0")
        params.add_param("os_name", "Windows")
        params.add_param("os_version", "10")
        params.add_param("cpu_core_num", "32")
        params.add_param("device_memory", "8")
        params.add_param("platform", "PC")
        params.add_param("downlink", "10")
        params.add_param("effective_type", "4g")
        params.add_param("round_trip_time", "0")
        try:
            params.with_web_id(auth, url)
            params.add_param("verifyFp", auth.cookie['s_v_web_id'])
            params.add_param("fp", auth.cookie['s_v_web_id'])
            params.add_param("msToken", auth.msToken)
        except Exception as e:
            raise HTTPException(status_code=500, detail="参数生成失败，请检查Cookie是否有效")
        params.with_a_bogus()

        resp = await self.http_get(f'{self.douyin_url}{api}', headers=headers.get(), cookies=auth.cookie,
                                   params=params.get())

        return resp

    async def parse_comments(self, dto: ParseCommentsInput):
        fields = [{
            "fields": {
                "评论内容": comment.text,
                "视频ID": comment.aweme_id,
                "评论时间": comment.create_time.timestamp(),
                "评论点赞数": comment.digg_count,
                "用户昵称": comment.user_name,
                "用户头像": comment.user_avatar,
                "用户SecID": comment.user_sec_uid,
            }
        }
            for comment in dto.comments]
        return {
            "fields": json.dumps(fields, ensure_ascii=False)
        }

    async def publish_videos(self, dto: PublishVideosInput):
        videos = dto.videos
        resource_id = str(uuid.uuid4())
        await self.cache.hset_ex(self.cache_namespace, f"resource:{resource_id}", jsonable_encoder(videos),
                                 7 * 24 * 60 * 60)

        return {"url": f"{app_settings.base_url}/videos/{resource_id.lower().strip()}?type=resource"}

    async def get_resource(self, resource_id: str):
        print("resource_id", resource_id)

        cached_videos = await self.cache.hget(self.cache_namespace, f"resource:{resource_id.lower().strip()}",
                                              json_decode=True)
        if not cached_videos:
            raise HTTPException(status_code=404, detail="资源不存在或已过期")
        videos = [Aweme(**video) for video in cached_videos]
        return videos
