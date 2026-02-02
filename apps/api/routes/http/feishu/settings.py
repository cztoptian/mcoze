from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redirect_url: str = "https://api.feishu.cn"

    class Config:
        env_file = ".env"
        env_prefix = "FEISHU_"
        extra = "ignore"


settings = Settings()
