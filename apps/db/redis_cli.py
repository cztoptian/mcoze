#!/usr/bin/python3
# -*- coding:utf-8 -*-
"""
@file: redis_cli.py
@time: 2024/11/19 下午2:47
@desc: 
"""
import asyncio
import json


class KeyValueStore(object):
    global_namespace = "__global__"

    def __init__(self, session=None) -> None:
        from apps.middlewares.tools import redis_cli
        self.redis_cli = redis_cli

    async def get(self, key, json_decode=False):
        return await self.hget(self.global_namespace, key, json_decode=json_decode)

    async def set(self, key, value):
        return await self.hset(self.global_namespace, key, value)

    async def hset(self, namespace, key, value):
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False, indent=4)
        await self.redis_cli.hset(namespace, key, value)

    async def hset_ex(self, namespace, key, value, expire_timer=1):
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False, indent=4)
        await self.redis_cli.hset(namespace, key, value)
        await self.redis_cli.expire(namespace, expire_timer)

    async def hget(self, namespace, key, json_decode=False):
        data = await self.redis_cli.hget(namespace, key)
        if data and json_decode:
            return json.loads(data)
        else:
            return data

    async def hdelete(self, namespace, key):
        await self.redis_cli.hdel(namespace, key)

    async def delete(self, key):
        await self.redis_cli.hdel(self.global_namespace, key)

    async def delete_name(self, namespace):
        await self.redis_cli.delete(namespace)

    async def hgetall(self, namespace, json_decode=False):
        data = await self.redis_cli.hgetall(namespace)
        if not json_decode:
            return data
        else:
            t = {}
            for k, v in data.items():
                t[k] = json.loads(v)
            return t


async def test():
    await KeyValueStore().hset("a", "a", 123)
    res = await KeyValueStore().hget("a", "a")
    # res = await KeyValueStore().hdelete("a", "a")
    print(res)


if __name__ == '__main__':
    asyncio.run(test())
