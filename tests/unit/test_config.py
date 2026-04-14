import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from src.core.config import Settings


def test_config_default_values():
    """Verify that default settings are loaded correctly."""
    settings = Settings()
    assert settings.ENV == "dev"
    assert settings.DB_PORT == 5432
    assert "postgresql+psycopg://" in settings.DATABASE_URL
    assert "redis://" in settings.REDIS_URL

def test_config_env_override(monkeypatch):
    """Verify that environment variables override defaults."""
    monkeypatch.setenv("ENV", "hml")
    monkeypatch.setenv("DB_PORT", "9999")

    settings = Settings()
    assert settings.ENV == "hml"
    assert settings.DB_PORT == 9999

def test_config_url_assembly():
    """Verify that URLs are correctly assembled when components are provided."""
    settings = Settings(
        DB_USER="custom_user",
        DB_PASSWORD="custom_password",
        DB_HOST="remote_host",
        DB_NAME="custom_db"
    )
    assert "postgresql+psycopg://" in settings.DATABASE_URL
    assert "custom_user:custom_password@remote_host:5432/custom_db" in settings.DATABASE_URL
