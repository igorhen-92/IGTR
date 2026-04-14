from typing import Any, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    IGTR Core Configuration.
    Uses pydantic-settings for type-safe environment-driven config.
    Supports dynamic overrides (logic prepared in get_config).
    """

    # Environment [hml, prod, dev]
    ENV: str = Field(default="dev")

    # Database
    DB_HOST: str = Field(default="localhost")
    DB_PORT: int = Field(default=5432)
    DB_USER: str = Field(default="igtr_user")
    DB_PASSWORD: str = Field(default="igtr_password")
    DB_NAME: str = Field(default="igtr_db")
    DATABASE_URL: Optional[str] = None

    # Redis
    REDIS_HOST: str = Field(default="localhost")
    REDIS_PORT: int = Field(default=6379)
    REDIS_URL: Optional[str] = None

    # Market Data
    MARKET_DATA_PROVIDER: str = Field(default="yfinance")

    # Telegram
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None

    # Logging
    LOG_LEVEL: str = Field(default="INFO")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def __init__(self, **values: Any):
        super().__init__(**values)
        # Assemble URLs if not provided
        if not self.DATABASE_URL:
            self.DATABASE_URL = f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        if not self.REDIS_URL:
            self.REDIS_URL = f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

# Global settings instance
settings = Settings()

def get_config() -> Settings:
    """
    Returns the current configuration.
    Prepared for future dynamic overrides from DB/Redis.
    """
    # Logic for dynamic overrides will be injected here in later phases
    return settings
