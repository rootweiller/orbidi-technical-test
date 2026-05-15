from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Orbidi Ticketing API"
    app_env: str = Field(default="local")
    debug: bool = Field(default=True)

    api_prefix: str = Field(default="/api/v1")

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/test",
    )

    jwt_secret_key: str = Field(default="change-me")
    jwt_algorithm: str = Field(default="HS256")
    jwt_expiration_minutes: int = Field(default=1440)

    google_client_id: str = Field(default="")

    openai_api_key: str | None = None
    openai_model: str = Field(default="gpt-3.5-turbo")

    local_storage_path: Path = Field(default=Path("storage/uploads"))
    max_attachment_size_mb: int = Field(default=10)

    appsync_graphql_endpoint: str | None = None
    appsync_api_key: str | None = None
    appsync_region: str = "us-east-1"
    notification_backend: str = "local"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()