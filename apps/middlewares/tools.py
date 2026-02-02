from redis.asyncio import Redis as AioRedis
from redis.asyncio.sentinel import Sentinel as AsyncSentinel

from apps.core.config import REDIS_MODE, REDIS_SENTINELS, REDIS_PASSWORD, REDIS_URL


def get_sentinel_master(sentinels: list, password, service_name="master") -> AioRedis:
    connect_config = {
        "socket_connect_timeout": 3,
        "decode_responses": True
    }

    sentinel = AsyncSentinel(sentinels, password=password, db=0)
    return sentinel.master_for(service_name, **connect_config)


def get_single(url) -> AioRedis:
    connect_config = {
        "socket_connect_timeout": 3,
        "decode_responses": True
    }
    return AioRedis.from_url(url, **connect_config)


if REDIS_MODE == "SENTINEL":
    sentinels = [i.split(":") for i in REDIS_SENTINELS.split(",")]
    redis_cli = get_sentinel_master(sentinels, REDIS_PASSWORD)
else:
    redis_cli = get_single(REDIS_URL)
