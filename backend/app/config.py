"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed runtime settings with safe defaults for deterministic evaluation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ArthaDesk AI — Indian Retail Research Desk"
    app_version: str = "1.0.0"
    eval_mode: bool = True
    database_path: str = str(Path(__file__).resolve().parent.parent.parent / "data" / "arthadesk.db")
    api_auth_key: str = "arthadesk-eval-key-2026"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    agent_timeout_seconds: float = 12.0
    max_token_budget_per_run: int = 16000
    rate_limit_per_minute: int = 120
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:8000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
