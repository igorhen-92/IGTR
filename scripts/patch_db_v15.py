import os
from dotenv import load_dotenv
from sqlalchemy import text
from datetime import datetime

load_dotenv()
from src.core.database_manager import SovereignDatabaseManager

def patch_db_v15_dashboard():
    print(f"[{datetime.now()}] Iniciando Patch V15 Schema - Liveness e Progresso...")
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        try:
            # evolution_jobs updates
            session.execute(text("ALTER TABLE evolution_jobs ADD COLUMN IF NOT EXISTS last_heartbeat TIMESTAMP;"))
            session.execute(text("ALTER TABLE evolution_jobs ADD COLUMN IF NOT EXISTS completed_variants INTEGER DEFAULT 0;"))
            session.execute(text("ALTER TABLE evolution_jobs ADD COLUMN IF NOT EXISTS total_variants INTEGER DEFAULT 1;"))
            
            # Atualiza os nulos criados
            session.execute(text("UPDATE evolution_jobs SET completed_variants = 0 WHERE completed_variants IS NULL;"))
            session.execute(text("UPDATE evolution_jobs SET total_variants = 1 WHERE total_variants IS NULL;"))
            
            # Adiciona current_asset em evolução
            session.execute(text("ALTER TABLE evolution_jobs ADD COLUMN IF NOT EXISTS current_asset VARCHAR(50);"))

            session.commit()
            print(f"[{datetime.now()}] PATCH APLICADO: last_heartbeat, completed_variants, total_variants e current_asset instanciados na Render!")
        except Exception as e:
            session.rollback()
            print(f"[{datetime.now()}] Erro no Patch SQL: {e}")

if __name__ == "__main__":
    patch_db_v15_dashboard()
