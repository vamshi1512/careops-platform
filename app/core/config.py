from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        extra="ignore",
    )

    app_name: str = "careops-platform"
    app_env: str = "development"
    app_version: str = "1.0.0"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://careops:careops@postgres:5432/careops"
    redis_url: str = "redis://redis:6379/0"
    cache_ttl_seconds: int = 60

    startup_retries: int = 10
    startup_retry_delay: int = 3
    auto_create_tables: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
