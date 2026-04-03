from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Career Intelligence Platform"
    debug: bool = True
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/career_intelligence"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")


settings = Settings()