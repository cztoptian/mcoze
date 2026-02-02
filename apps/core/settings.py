from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    base_url: str = "https://api.example.com"

    class Config:
        env_file = ".env"
        env_prefix = "APP_"
        extra = "ignore"


settings = Settings()
