import os
import re

router_v2_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "routers", "cockpit_v2.py"))

with open(router_v2_path, "r", encoding="utf-8") as f:
    router_v2 = f.read()

# Replace hardcoded chart endpoints with dynamic ones that read parameters_json
old_underwater = """@router.get("/setups/{setup_id}/underwater_curve")
def setup_underwater(setup_id: str):
    return {"curve": []}"""

new_underwater = """@router.get("/setups/{setup_id}/underwater_curve")
def setup_underwater(setup_id: str):
    try:
        from sqlalchemy import text
        from src.core.database_manager import SovereignDatabaseManager
        import json
        db = SovereignDatabaseManager()
        with db.get_session() as s:
            row = s.execute(text("SELECT parameters_json FROM quant.evolution_variants WHERE variant_name = :id"), {"id": setup_id}).fetchone()
            if row and row[0]:
                p = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                if isinstance(p, str): p = json.loads(p)
                return {"curve": p.get("underwater_curve", [])}
    except Exception as e:
        pass
    return {"curve": []}"""

old_mfe = """@router.get("/setups/{setup_id}/mfe_mae_scatter")
def setup_mfe_mae(setup_id: str):
    return {"scatter": []}"""

new_mfe = """@router.get("/setups/{setup_id}/mfe_mae_scatter")
def setup_mfe_mae(setup_id: str):
    try:
        from sqlalchemy import text
        from src.core.database_manager import SovereignDatabaseManager
        import json
        db = SovereignDatabaseManager()
        with db.get_session() as s:
            row = s.execute(text("SELECT parameters_json FROM quant.evolution_variants WHERE variant_name = :id"), {"id": setup_id}).fetchone()
            if row and row[0]:
                p = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                if isinstance(p, str): p = json.loads(p)
                return {"scatter": p.get("mfe_mae_scatter", [])}
    except:
        pass
    return {"scatter": []}"""

old_mc = """@router.get("/setups/{setup_id}/monte_carlo")
def setup_monte_carlo(setup_id: str):
    return {"curves": []}"""

new_mc = """@router.get("/setups/{setup_id}/monte_carlo")
def setup_monte_carlo(setup_id: str):
    try:
        from sqlalchemy import text
        from src.core.database_manager import SovereignDatabaseManager
        import json
        db = SovereignDatabaseManager()
        with db.get_session() as s:
            row = s.execute(text("SELECT parameters_json FROM quant.evolution_variants WHERE variant_name = :id"), {"id": setup_id}).fetchone()
            if row and row[0]:
                p = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                if isinstance(p, str): p = json.loads(p)
                return {"curves": p.get("monte_carlo_paths", [])}
    except:
        pass
    return {"curves": []}"""

router_v2 = router_v2.replace(old_underwater, new_underwater)
router_v2 = router_v2.replace(old_mfe, new_mfe)
router_v2 = router_v2.replace(old_mc, new_mc)

with open(router_v2_path, "w", encoding="utf-8") as f:
    f.write(router_v2)

print("Backend updated to fetch dynamic quantitative vectors from JSON.")
