#!/usr/bin/python3
# -*- coding:utf-8 -*-
"""
@file: event.py
@time: 2024/11/1 下午2:47
@desc: 
"""
import os
import signal
import traceback
from asyncio import exceptions

from fastapi import FastAPI

from apps.core.config import init_log
from apps.db.base import workflow_db
from apps.utils.ref_tasks import async_task_manager


async def create_database():
    try:
        await workflow_db.create_all()
        init_log.info("Database and tables created.")
    except Exception as ex:
        init_log.info(f"create db in start error: {traceback.format_exc()}")


async def create_dirs():
    dir_names = ['logs']
    for dir_name in dir_names:
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)


async def start_app():
    try:
        await create_dirs()
        # 创建异步任务
        # async_task_manager << create_dirs()
    except exceptions.TimeoutError:
        raise exceptions.TimeoutError
    except Exception as e:
        raise e


async def stop_app():
    try:
        # 强制关闭主进程
        os.kill(os.getpid(), signal.SIGKILL)
    except ProcessLookupError:
        pass


async def life_span(app: FastAPI):
    await start_app()
    yield
    await stop_app()
