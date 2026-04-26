import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
import json

def clean_database():
    db = SovereignDatabaseManager()
    with db.get_session() as s:
        print("Limpando dependências (evolution_hypotheses)...")
        # First delete hypotheses belonging to non-promoted variants
        s.execute(text('''
            DELETE FROM quant.evolution_hypotheses 
            WHERE variant_id IN (
                SELECT id FROM quant.evolution_variants 
                WHERE is_promoted = false OR is_promoted IS NULL
            )
        '''))
        
        print("Limpando setups reprovados (evolution_variants)...")
        # Then delete the variants
        s.execute(text('''
            DELETE FROM quant.evolution_variants 
            WHERE is_promoted = false OR is_promoted IS NULL
        '''))
        
        s.commit()
        print("Limpeza do banco de dados concluída com sucesso (Cascade manual executado).")

        # Re-verify the 100 setups documentation
        rows = s.execute(text("SELECT variant_name, pine_script_orchestrator, parameters_json FROM quant.evolution_variants")).fetchall()
        missing = 0
        for r in rows:
            doc = r[1]
            if not doc or "//@version=" not in str(doc):
                missing += 1
        
        print(f"Auditoria Pós-Limpeza: {len(rows)} setups totais no banco.")
        print(f"Setups com Pine Script Blueprint malformado: {missing}")

if __name__ == '__main__':
    clean_database()
