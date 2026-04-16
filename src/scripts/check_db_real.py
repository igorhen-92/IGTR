import os
import psycopg2
from dotenv import load_dotenv

def run_audit():
    # Load .env
    dotenv_path = r'C:\Projetos\IGTR\infra\Config\.env'
    print(f"[DEBUG] Loading .env from: {dotenv_path}")
    load_dotenv(dotenv_path)
    
    db_url = os.getenv('DATABASE_URL')
    if not db_url:
        print("[ERROR] DATABASE_URL not found in .env")
        return

    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        
        print("\n--- 1. LIST ALL TABLES ---")
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
        tables = cur.fetchall()
        for t in tables:
            print(f"Table: {t[0]}")
            
        # 1. market_bars
        print("\n--- 2. market_bars AUDIT ---")
        cur.execute("SELECT COUNT(*) FROM market_bars;")
        count = cur.fetchone()[0]
        print(f"COUNT(*): {count}")
        if count > 0:
            cur.execute("SELECT MAX(time) FROM market_bars;")
            print(f"MAX(time): {cur.fetchone()[0]}")
        
        # 2. quote_snapshots
        print("\n--- 3. quote_snapshots AUDIT ---")
        cur.execute("SELECT COUNT(*) FROM quote_snapshots;")
        print(f"COUNT(*): {cur.fetchone()[0]}")
        
        # 3. ingest_runs
        print("\n--- 4. ingest_runs AUDIT ---")
        cur.execute("SELECT COUNT(*) FROM ingest_runs;")
        print(f"COUNT(*): {cur.fetchone()[0]}")
        
        # 4. provider_logs
        print("\n--- 5. provider_logs AUDIT ---")
        cur.execute("SELECT COUNT(*) FROM provider_logs;")
        log_count = cur.fetchone()[0]
        print(f"COUNT(*): {log_count}")
        if log_count > 0:
            cur.execute("SELECT * FROM provider_logs ORDER BY created_at DESC LIMIT 5;")
            for r in cur.fetchall(): print(r)

        cur.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")

if __name__ == "__main__":
    run_audit()
