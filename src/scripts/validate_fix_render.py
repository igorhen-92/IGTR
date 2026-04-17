import os
import sys
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Add src to path
sys.path.append(os.getcwd())

from src.models.ops import IngestRun

def validate_render_fix():
    load_dotenv('.env')
    db_url = os.getenv('DATABASE_URL')
    print(f"--- VALIDANDO FIX: INGESTRUN NO RENDER ---")
    
    # 1. Prova de Schema (SQL Bruto)
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'ingest_runs';")
    cols = [c[0] for c in cur.fetchall()]
    print(f"[PROVA D] Schema ingest_runs no Postgres: {cols}")
    
    # 2. Teste de Inserção Real (Model SQLAlchemy)
    engine = create_engine(db_url)
    with Session(engine) as session:
        try:
            print("[TEST] Tentando instanciar IngestRun com provider_priority...")
            test_run = IngestRun(
                provider_id="render_fix_validator",
                status="success",
                started_at=datetime.now(timezone.utc),
                provider_priority={"primary": "yfinance", "secondary": "stooq"},
                metadata_json={"validation": "hard_gate_v2"}
            )
            session.add(test_run)
            session.commit()
            print(f"[OK] Inserção realizada com sucesso. ID: {test_run.id}")
        except Exception as e:
            session.rollback()
            print(f"[FAIL] Erro ao persistir IngestRun: {e}")

    # 3. Prova de Ingestão (Market Bars)
    print("\n--- PROVA F: STATUS DE INGESTÃO ---")
    cur.execute("SELECT COUNT(*) FROM market_bars;")
    count = cur.fetchone()[0]
    print(f"Total de registros em market_bars: {count}")
    
    cur.execute("SELECT MAX(time) FROM market_bars;")
    max_time = cur.fetchone()[0]
    print(f"Max Timestamp (Rule 4 Freshness): {max_time}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    validate_render_fix()
