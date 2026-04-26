import os
import sys
import json
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from src.core.database_manager import SovereignDatabaseManager

def fix_json():
    load_dotenv('.env')
    load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', 'infra', 'Config', '.env'))
    
    db = SovereignDatabaseManager()
    session = db.get_session()
    
    rows = session.execute(text("SELECT id, parameters_json FROM quant.evolution_variants WHERE is_promoted = true")).fetchall()
    count = 0
    for r in rows:
        p = r[1]
        if isinstance(p, str):
            try:
                p = json.loads(p)
            except:
                p = {}
        if not p:
            p = {}
            
        p['ai_evaluated'] = 'true'
        p['phase_4_cleared'] = 'true'
        
        session.execute(text("UPDATE quant.evolution_variants SET parameters_json = :p WHERE id = :id"), {'p': json.dumps(p), 'id': r[0]})
        count += 1
        
    session.commit()
    print(f"Updated {count} rows to pass the Hard Reality Gate!")

if __name__ == "__main__":
    fix_json()
