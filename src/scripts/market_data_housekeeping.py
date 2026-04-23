import os
import time
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv

import sys
sys.path.append(os.getcwd())

def run_housekeeping():
    """
    IGTR Maintenance Job: Keeps market data within D-730 window.
    Rule 13: Storage Hygiene.
    """
    # Load .env locally; on Render, DATABASE_URL is injected as env var
    load_dotenv('.env')
    load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', 'infra', 'Config', '.env'))
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("[ERROR] DATABASE_URL not found. Housekeeping aborted.")
        return

    print("=== [IGTR] INITIALIZING INDEPENDENT HOUSEKEEPING (D-730 GUARD) ===")
    now = datetime.now(timezone.utc)
    
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        
        # 1. Market Data Cleanup (Strict D-730)
        print(f"[{now.isoformat()}] Phase 1: Cleaning market_bars...")
        cur.execute("DELETE FROM market.market_bars WHERE time < NOW() - INTERVAL '730 days';")
        deleted_count = cur.rowcount
        print(f"    -> Records deleted: {deleted_count}")
        
        # 2. Log Maintenance Event
        print(f"[{now.isoformat()}] Phase 2: Logging maintenance event...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS system_changes_log (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                component VARCHAR(50),
                change_type VARCHAR(50),
                description TEXT,
                author VARCHAR(50)
            );
        """)
        cur.execute("""
            INSERT INTO system_changes_log (timestamp, component, change_type, description, author)
            VALUES (%s, 'DATABASE', 'MAINTENANCE', %s, 'HOUSEKEEPING_BOT');
        """, (now, f"Purged {deleted_count} stale market bars (>D-730)"))
        
        conn.commit()
        print(f"=== [IGTR] HOUSEKEEPING COMPLETED SUCCESSFULLY. ===")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[CRITICAL] Housekeeping failed: {e}")

if __name__ == "__main__":
    run_housekeeping()
