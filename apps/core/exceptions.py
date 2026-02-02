#!/usr/bin/python3
# -*- coding:utf-8 -*-
"""
@file: exceptions.py
@time: 2024/11/28 下午4:44
@desc: 
"""


class CustomException(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        self.data = {}


class ParamsException(CustomException):
    pass


class DataBaseException(CustomException):
    pass
