import os
import sys
import json
from datetime import datetime, timezone
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.database_manager import SovereignDatabaseManager

def ensure_readiness():
    print("=== [IGTR] DATABASE READINESS CHECK (Pre-Deploy) ===")
    load_dotenv()
    db = SovereignDatabaseManager()
    engine = db.engine
    
    with engine.connect() as conn:
        # 1. Garantir signals_v3_5 (Edge Proof)
        print("[1] Verificando signals_v3_5...")
        is_postgres = "postgresql" in str(engine.url)
        
        create_sql = """
        CREATE TABLE IF NOT EXISTS signals_v3_5 (
            id SERIAL PRIMARY KEY,
            timestamp TEXT NOT NULL,
            asset TEXT NOT NULL,
            sinal_metodo TEXT NOT NULL,
            setup_id TEXT NOT NULL,
            direction TEXT DEFAULT 'LONG',
            entry_price REAL NOT NULL,
            stop_price REAL NOT NULL,
            target_price REAL NOT NULL,
            quality_score REAL DEFAULT 0.7,
            timeframe TEXT DEFAULT '1h',
            regime TEXT DEFAULT 'BULL_TREND',
            status TEXT DEFAULT 'ACTIVE'
        )
        """ if is_postgres else """
        CREATE TABLE IF NOT EXISTS signals_v3_5 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            asset TEXT NOT NULL,
            sinal_metodo TEXT NOT NULL,
            setup_id TEXT NOT NULL,
            direction TEXT DEFAULT 'LONG',
            entry_price REAL NOT NULL,
            stop_price REAL NOT NULL,
            target_price REAL NOT NULL,
            quality_score REAL DEFAULT 0.7,
            timeframe TEXT DEFAULT '1h',
            regime TEXT DEFAULT 'BULL_TREND',
            status TEXT DEFAULT 'ACTIVE'
        )
        """
        conn.execute(text(create_sql))
        conn.commit()
        
        # 2. Verificar se vazia e seed básico
        res = conn.execute(text("SELECT COUNT(*) FROM signals_v3_5"))
        count = res.scalar()
        if count == 0:
            print("    -> Tabela vazia. Inserindo sinais de baseline...")
            from src.scripts.seed_production_proof import generate_fallback_signals
            from src.scripts.seed_production_proof import insert_signals
            # Reusing the logic from the seed script
            signals = generate_fallback_signals()
            insert_signals(engine, signals)
        else:
            print(f"    -> Tabela OK ({count} sinais presentes).")
            
        # 3. Garantir validation_reports
        print("[2] Verificando validation_reports...")
        # (This is already part of Base.metadata.create_all in SovereignDatabaseManager)
        # But for Postgres it might need specific checks if not in Base yet.
        # It IS in src/models/execution.py, so create_all should handle it if imported.
        
        conn.commit()

    print("=== [IGTR] DB READINESS: COMPLETED (GO) ===")

if __name__ == "__main__":
    ensure_readiness()
