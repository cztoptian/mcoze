#!/usr/bin/python3
# -*- coding:utf-8 -*-
"""
@file: log.py
@time: 2024/11/1 下午2:58
@desc: 
"""
from loguru import logger

log_config = {"rotation": "50 MB", "retention": 5}
LOG_FORMAT = "[{time:YYYY-MM-DD HH:mm:ss.SSS}] |{process}|{thread}| <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"


def make_filter(name):
    def my_filter(record):
        return record["extra"].get("bind_name") == name

    return my_filter


def _add_handler(filepath, logger_name, **kwargs):
    """
    Add a handler for the global logger
    :param filepath: a file path the handler writes log to.
    :param logger_name: the name to bind in your program.
    :param kwargs: customized param like rotation, retention, etc.
    :return: None
    """
    return logger.add(filepath, filter=make_filter(logger_name), format=LOG_FORMAT, **kwargs)


def get_logger(logger_path: str, **kwargs):
    """
    Thanks to loguru, getting logger can be so easy.
    :param logger_path:
    :param kwargs: customized param like rotation, retention, etc.
    :return: a logger which binds to your desired handler
    """
    logger_name = logger_path.split("/")[-1].split(".")[0]

    if not kwargs:
        kwargs = log_config

    handler_id = _add_handler(logger_path, logger_name, **kwargs)
    _logger = logger.bind(bind_name=logger_name)
    _logger.__setattr__("logger_name", logger_name)
    _logger.__setattr__("handler_id", handler_id)

    return _logger
