try:
    import aiohttp
except ImportError:
    import os

    os.system("pip install aiohttp")
    import aiohttp

import asyncio


async def async_request(methods, url, **kwargs) -> bytes:
    if "ssl" not in kwargs:
        kwargs["ssl"] = False

    async with aiohttp.ClientSession(raise_for_status=False) as session:
        async with session.request(methods, url, **kwargs) as response:
            return await response.read()


async def async_get(url, **kwargs) -> bytes:
    return await async_request("GET", url, **kwargs)


async def async_post(url, **kwargs) -> bytes:
    return await async_request("POST", url, **kwargs)


async def async_put(url, **kwargs) -> bytes:
    return await async_request("PUT", url, **kwargs)


async def async_delete(url, **kwargs) -> bytes:
    return await async_request("DELETE", url, **kwargs)


async def async_patch(url, **kwargs) -> bytes:
    return await async_request("PATCH", url, **kwargs)


async def async_head(url, **kwargs) -> bytes:
    return await async_request("HEAD", url, **kwargs)


async def async_optional(url, **kwargs) -> bytes:
    return await async_request("OPTIONS", url, **kwargs)


async def main():
    print((await async_get("http://www.baidu.com")).decode("utf-8"))


if __name__ == '__main__':
    asyncio.run(main())
