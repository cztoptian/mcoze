#!/usr/bin/python3
# -*- coding:utf-8 -*-
"""
@file: time_zone_change.py
@time: 2024/11/19 下午3:39
@desc: 
"""
from datetime import datetime

import pytz

from apps.core.config import TIME_ZONE


#
async def time_to_local(timer: datetime):
    if not timer:
        return ""
    utc = pytz.utc
    local_timezone = pytz.timezone(TIME_ZONE)
    return timer.replace(tzinfo=utc).astimezone(local_timezone).strftime('%Y-%m-%d %H:%M:%S')


async def timestamp_to_datatime(timestamp: int) -> str:
    return await time_to_local(datetime.fromtimestamp(timestamp))
