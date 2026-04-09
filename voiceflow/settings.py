"""Application settings via Pydantic v2 BaseSettings.

All configuration comes from environment variables, with `.env` file support.
Never hardcode URLs or ports — always reference ``settings.*``.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """VoiceFlow AI application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # VOICEVOX Engine
    voicevox_url: str = "http://localhost:50021"

    # API Server
    api_host: str = "0.0.0.0"
    api_port: int = 8080
    api_secret_key: str = "change-me-in-production"

    # Output
    default_format: str = "wav"
    output_dir: Path = Path("./output")


# Module-level singleton — import this everywhere
settings = Settings()
