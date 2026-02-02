from sqlalchemy import Integer, Column, DateTime, func


class BaseModel(object):
    update_time = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.current_timestamp(),
                         nullable=True,
                         comment="更新时间")
    create_time = Column(DateTime(timezone=True), server_default=func.now(), nullable=True,
                         comment="创建时间")
    delete_time = Column(DateTime(timezone=True), default=func.now(), nullable=True, comment="删除时间")
    is_deleted = Column(Integer, default=0, comment="是否删除0：未删除，1：已删除")
