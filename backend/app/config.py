"""Config module."""
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    google_cloud_project: str = ""
    google_cloud_location: str = "asia-southeast1"
    google_application_credentials: str = ""
    gemini_model: str = "gemini-3.5-flash"
    clickhouse_host: str = ""
    clickhouse_port: int = 8443
    clickhouse_username: str = "default"
    clickhouse_password: str = ""
    clickhouse_database: str = "default"
    gcs_bucket: str = ""
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"
    alert_webhook_url: str = ""
    class Config:
        env_file = ".env"
        extra = "ignore"

@lru_cache()
def get_settings() -> Settings:
    return Settings()
