import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
import json

def audit():
    db = SovereignDatabaseManager()
    with db.get_session() as s:
        # Count total
        total = s.execute(text("SELECT COUNT(*) FROM quant.evolution_variants")).fetchone()[0]
        promoted = s.execute(text("SELECT COUNT(*) FROM quant.evolution_variants WHERE is_promoted = true")).fetchone()[0]
        to_delete = total - promoted
        
        # Check if the 100 have docs
        rows = s.execute(text("SELECT variant_id, pine_script_orchestrator FROM quant.evolution_variants WHERE is_promoted = true")).fetchall()
        
        missing_docs = 0
        for r in rows:
            doc = r[1]
            if not doc or "//@version=5" not in str(doc):
                missing_docs += 1
                
        print(f"Total in DB: {total}")
        print(f"Promoted: {promoted}")
        print(f"To Delete: {to_delete}")
        print(f"Promoted missing valid Pine Script doc: {missing_docs}")

if __name__ == '__main__':
    audit()
