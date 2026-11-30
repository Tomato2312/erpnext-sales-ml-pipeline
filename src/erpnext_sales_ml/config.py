"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings; secrets should be supplied through the environment."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    erpnext_base_url: str = "http://localhost:8080"
    erpnext_api_key: str = ""
    erpnext_api_secret: str = ""
    erpnext_timeout_seconds: int = Field(default=30, ge=1, le=300)
    database_url: str = "postgresql+psycopg://erpnext_ml:erpnext_ml@localhost:5432/erpnext_ml"
    feature_store_path: Path = Path("data/processed/feature_store.duckdb")
    model_dir: Path = Path("models")
    api_url: str = "http://localhost:8000"

    @property
    def erpnext_token(self) -> str:
        if not self.erpnext_api_key or not self.erpnext_api_secret:
            return ""
        return f"token {self.erpnext_api_key}:{self.erpnext_api_secret}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
