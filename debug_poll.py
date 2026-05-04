from dotenv import load_dotenv
load_dotenv('infra/Config/.env')
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
import traceback

try:
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        result = session.execute(text("""
            SELECT id, assets_json, setup_types_json, contract_used, phases 
            FROM quant.evolution_jobs 
            WHERE status IN ('PENDING', 'PROCESSING') 
            LIMIT 1 FOR UPDATE SKIP LOCKED
        """)).fetchone()
        print("RAW RESULT:", result)
        
        if result:
            job_id, assets_json, setup_types_json, contract_used, phases_db = result
            print("UNPACKED:", job_id, assets_json, setup_types_json, contract_used, phases_db)
except Exception as e:
    print("EXCEPTION:", e)
    traceback.print_exc()
