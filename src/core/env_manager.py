import os
from dotenv import load_dotenv

load_dotenv()

class EnvManager:
    """Epic 6.1: Sub-Engine Environment Manager."""
    ENV_MODE = os.getenv("IGTR_ENV", "HML").upper()
    
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    
    DATA_PATH = os.path.join(BASE_DIR, "src", "dashboard", "data", ENV_MODE.lower())
    LOGS_PATH = os.path.join(BASE_DIR, "logs", ENV_MODE)
    
    @classmethod
    def initialize_paths(cls):
        os.makedirs(os.path.dirname(cls.DATA_PATH), exist_ok=True) # Ensure data/ exists
        os.makedirs(cls.DATA_PATH, exist_ok=True)
        os.makedirs(cls.LOGS_PATH, exist_ok=True)
        print(f"🌍 [ENV_MANAGER] Modo Operacional Ativo: {cls.ENV_MODE}. Silo: {cls.DATA_PATH}")

if __name__ == "__main__":
    EnvManager.initialize_paths()
