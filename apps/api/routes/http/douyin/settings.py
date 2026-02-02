from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    videos_cache_expire_seconds: int = 10 * 60  # 视频缓存过期时间，单位为秒，默认10分钟
    comments_cache_expire_seconds: int = 10 * 60  # 评论缓存过期时间，单位为秒，默认10分钟
    favorites_cache_expire_seconds: int = 10 * 60  # 喜欢视频缓存过期时间，单位为秒，默认10分钟
    
    class Config:
        env_file = ".env"
        env_prefix = "DOUYIN_"
        extra = "ignore"


settings = Settings()
