from starlette.config import Config

from apps.core.log import get_logger

config = Config(".env")

HIFLY_TOKEN = config("HIFLY_TOKEN", cast=str, default="")  # 飞影数字人token

# ---------------------------阿里云OSS-------------------------------------
OSS_ACCESS_KEY_ID: str = config("OSS_ACCESS_KEY_ID", cast=str, default="")  # 阿里云oss access_key_id
OSS_ACCESS_KEY_SECRET: str = config("OSS_ACCESS_KEY_SECRET", cast=str, default="")  # 阿里云oss access_key_secret
OSS_REGION: str = config("OSS_REGION", cast=str, default="cn-shanghai")  # 阿里云oss region
OSS_ENDPOINT: str = config("OSS_ENDPOINT", cast=str, default="oss-cn-shanghai.aliyuncs.com")  # 阿里云oss endpoint
OSS_BUCKET: str = config("OSS_BUCKET", cast=str, default="luffy-cz")  # 阿里云oss bucket名称
OSS_TEMP_DIR: str = config("OSS_TEMP_DIR", cast=str, default="oss_temp_files")  # 阿里云oss 临时文件存储目录

# ---------------------------项目基础配置-------------------------------------
COZE_API_TOKEN: str = config("COZE_API_TOKEN", cast=str, default="")

DEBUG: bool = config("DEBUG", cast=bool, default=True)
VERSION: str = config("VERSION", cast=str, default="0.0.1")
TIME_ZONE: str = config("TIME_ZONE", cast=str, default="Asia/Shanghai")
LANGUAGE: str = config("LANGUAGE", cast=str, default="chinese")
SECRET_KEY: str = config("SECRET_KEY", cast=str, default="luffy_city")
SECRET_NAME: str = config("SECRET_NAME", cast=str, default="水手")
# ---------------------------PG-------------------------------------
DB_ENGINE_URL: str = config("DB_ENGINE_URL", cast=str,
                            default="postgresql+asyncpg://postgres:postgres@127.0.0.1:15432/shui_shou")
DB_NAME: str = config("DB_NAME", cast=str, default="py_project")
POOL_SIZE: int = config("POOL_SIZE", cast=int, default=10)
MAX_OVERFLOW: int = config("MAX_OVERFLOW", cast=int, default=20)
POOL_TIMEOUT: int = config("POOL_TIMEOUT", cast=int, default=30_60)
POOL_RECYCLE: int = config("POOL_RECYCLE", cast=int, default=3600)
BULK_INSERT_SIZE: int = config("BULK_INSERT_SIZE", cast=int, default=1000)
# ---------------------------Redis-------------------------------------
REDIS_MODE: str = config("REDIS_MODE", cast=str, default="SINGLE")  # SENTINEL 集群  SINGLE 单机
REDIS_URL: str = config("REDIS_URL", cast=str, default="redis://:123456@127.0.0.1:16379/0")
REDIS_PASSWORD: str = config("REDIS_PASSWORD", cast=str, default="123456")
# redis 哨兵模式服务
REDIS_SENTINELS: str = config("REDIS_SENTINELS", cast=str, default="127.0.0.1:6379,127.0.0.1:6380,127.0.0.1:6381")
# ---------------------------向量数据库服务相关配置-------------------------------------
VECTOR_DB_SERVER_URL: str = config("VECTOR_DB_SERVER_URL", cast=str, default="http://127.0.0.1:19530")
# ---------------------------用户相关配置-------------------------------------
USER_ID: str = config("USER_ID", cast=str, default="testUser")
USER_MAX_KNOWLEDGE_COUNT: int = config("USER_MAX_KNOWLEDGE_COUNT", cast=int, default=10)
# ---------------------------日志相关配置-------------------------------------
init_log = get_logger("logs/init_log.log")
task_log = get_logger("logs/task_log.log")
ws_log = get_logger("logs/ws_log.log")
db_log = get_logger("logs/db_log.log")
err_log = get_logger("logs/err_log.log")
logger_req_get = get_logger("logs/logger_req_get.log")
logger_req_post = get_logger("logs/logger_req_post.log")
