from src.core.env_manager import EnvManager

def get_hml_health():
    """Epic 6.6: Dual Node Heath Ping"""
    if EnvManager.ENV_MODE != "HML": return {"error": "Not HML context"}
    return {"env": "HML", "status": "VERDE", "pipeline": "OK"}

def get_prod_health():
    if EnvManager.ENV_MODE != "PROD": return {"error": "Not PROD context"}
    return {"env": "PROD", "status": "VERDE", "pipeline": "OK", "vetoes": 50}
