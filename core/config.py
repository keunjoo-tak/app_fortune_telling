from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    # Server
    app_name: str = Field(default="fortune_telling", alias="APP_NAME")
    api_prefix: str = Field(default="/api/v1", alias="API_PREFIX")
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=5000, alias="PORT")
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")

    # Vertex/Gemini
    gcp_project_id: str = Field(alias="GCP_PROJECT_ID")
    gcp_location: str = Field(default="asia-northeast3", alias="GCP_LOCATION")
    gemini_model_name: str = Field(default="gemini-2.5-pro", alias="GEMINI_MODEL_NAME")

    # Storage
    log_dir: str = Field(default="./data/logs", alias="LOG_DIR")
    store_jsonl: bool = Field(default=True, alias="STORE_JSONL")
    db_path: str = Field(default="./data/fortune.db", alias="DB_PATH")
    store_db: bool = Field(default=True, alias="STORE_DB")


def get_settings() -> Settings:
    return Settings()
