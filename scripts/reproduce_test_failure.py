import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.config import Settings

def debug():
    print("DEBUG: Checking Settings default values")
    settings = Settings()
    print(f"ENV: {settings.ENV}")
    print(f"DB_PORT: {settings.DB_PORT}")
    print(f"DATABASE_URL: {settings.DATABASE_URL}")
    
    # Simulating test_config_default_values
    try:
        assert settings.ENV == "dev"
        assert settings.DB_PORT == 5432
        assert "postgresql://" in settings.DATABASE_URL
        print("Test 1 OK")
    except Exception as e:
        print(f"Test 1 FAILED: {e}")

    # Simulating test_config_url_assembly
    print("\nDEBUG: Checking Settings URL assembly")
    settings = Settings(
        DB_USER="custom_user",
        DB_PASSWORD="custom_password",
        DB_HOST="remote_host",
        DB_NAME="custom_db"
    )
    print(f"DATABASE_URL: {settings.DATABASE_URL}")
    try:
        expected = "custom_user:custom_password@remote_host:5432/custom_db"
        assert expected in settings.DATABASE_URL
        print("Test 2 OK")
    except Exception as e:
        print(f"Test 2 FAILED: {e}")

if __name__ == "__main__":
    debug()
