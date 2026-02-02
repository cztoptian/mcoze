import traceback

from sqlalchemy import select, insert, text, func, delete, update

from apps.core.config import db_log, BULK_INSERT_SIZE
from apps.core.exceptions import DataBaseException
from apps.core.status_code import StatusCode
from apps.utils.time_zone_change import time_to_local


class DBTools(object):

    @classmethod
    async def get_data_list(cls, session, query_list=[], filed_list=[], page_size=10, page_index=1,
                            ignore_size=False,
                            only_count=False, order_by=None):
        try:
            if page_index < 1:
                page_index = 1
            select_data = select(cls)
            if query_list:
                select_data = select_data.where(*query_list)

            count_sql = select(func.count(text("*"))).select_from(cls).where(*query_list)
            count = (await session.execute(count_sql)).scalars().first()
            if only_count:
                return count, []
            if not ignore_size:
                select_data = select_data.limit(page_size).offset((page_index - 1) * page_size)
            if order_by:
                select_data = select_data.order_by(*order_by)

            result = await session.execute(select_data)
            data_list = result.scalars().all()
            data_json_list = []
            for data_model in data_list:
                data_dic = await cls.trans_data_to_dict(filed_list, data_model)
                data_json_list.append(data_dic)
            return count, data_json_list
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @classmethod
    async def get_one_data(cls, session, query_list=[], filed_list=[]):
        try:
            select_data = select(cls)
            if query_list:
                select_data = select_data.where(*query_list)
            result = await session.execute(select_data)
            data_model = result.scalars().first()
            data_dic = await cls.trans_data_to_dict(filed_list, data_model)
            return data_dic
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @classmethod
    async def delete_data(cls, session, query_list=[], real_delete: bool = False):
        try:
            if real_delete:
                _orm = delete(cls).where(*query_list)
            else:
                _orm = update(cls).where(*query_list).values(**{
                    "is_deleted": 1
                })
            await session.execute(_orm)
            await session.commit()
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            await session.rollback()
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @classmethod
    async def recover_delete_data(cls, session, query_list=[]):
        try:
            _orm = update(cls).where(*query_list).values(**{
                "is_deleted": 0
            })
            await session.execute(_orm)
            await session.commit()
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            await session.rollback()
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @classmethod
    async def update_data(cls, session, query_list=[], data={}):
        try:
            _orm = update(cls).where(*query_list).values(**data)
            await session.execute(_orm)
            await session.commit()
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            await session.rollback()
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @classmethod
    async def add_data(cls, session, data={}):
        if not data:
            return
        try:
            _orm = insert(cls).values(**data)
            await session.execute(_orm)
            await session.commit()
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            await session.rollback()
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @classmethod
    async def add_data_list(cls, session, data_list=[]):
        if not data_list:
            return
        try:
            for chuck in range(0, len(data_list), BULK_INSERT_SIZE):
                _orm = insert(cls).values(data_list[chuck:chuck + BULK_INSERT_SIZE])
                await session.execute(_orm)
                await session.commit()
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            await session.rollback()
            raise DataBaseException(StatusCode.ERROR, f"{e}")

    @staticmethod
    async def trans_data_to_dict(filed_list, data_model):
        data_dic = {}
        for filed_name in filed_list:
            if "_time" in filed_name:
                data_dic[filed_name] = await time_to_local(getattr(data_model, filed_name, ""))
            elif "pass_word" in filed_name:
                continue
            else:
                data_dic[filed_name] = getattr(data_model, filed_name, "")
        return data_dic

    @classmethod
    async def raw_sql(cls, session, sql, params=None):
        if not sql:
            return []
        try:
            stmt = text(sql)
            # 绑定参数
            if params:
                stmt = stmt.bindparams(**params)
            result = await session.execute(stmt)
            return result.fetchall()
        except Exception as e:
            db_log.error(f"{e},{traceback.format_exc()}")
            raise DataBaseException(StatusCode.ERROR, f"{e}")
