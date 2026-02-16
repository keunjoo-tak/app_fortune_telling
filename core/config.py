# app/core/config.py

from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # ===== Application =====
    APP_NAME: str = "ai-service"
    APP_ENV: str = Field(default="local", description="local | dev | prod")
    DEBUG: bool = False

    # ===== Server =====
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ===== AI / Model =====
    LLM_PROVIDER: str = "openai"   # openai | vertex | local
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_TIMEOUT: int = 60

    # ===== External =====
    OPENAI_API_KEY: str | None = None
    VERTEX_PROJECT_ID: str | None = None

    # ===== Observability =====
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    """
    앱 전체에서 동일한 Settings 인스턴스를 사용하기 위한 캐시
    """
    return Settings()
