import os
import json
import psycopg2
from dotenv import load_dotenv
from datetime import datetime, timezone

def research_institutional_state():
    print("=== [IGTR] INSTITUTIONAL STATE RESEARCH ===")
    load_dotenv()
    db_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    # 1. Prova de Versões Promovidas
    print("\n[1] Promoted Variants Audit:")
    cur.execute("""
        SELECT v.variant_name, v.wave_id, v.sharpe_ratio, v.is_shortlisted 
        FROM evolution_variants v 
        ORDER BY v.id DESC LIMIT 5
    """)
    variants = cur.fetchall()
    for v in variants:
        print(f"  - Name: {v[0]} | Wave: {v[1]} | Sharpe: {v[2]} | Shortlisted: {v[3]}")
        
    # 2. Cron Execution History (Render)
    print("\n[2] Cron/Run History (Last 10):")
    cur.execute("""
        SELECT provider_id, started_at, finished_at, status 
        FROM ingest_runs 
        ORDER BY id DESC LIMIT 5
    """)
    runs = cur.fetchall()
    for r in runs:
        print(f"  - Job: {r[0]} | Start: {r[1]} | Status: {r[3]}")
        
    # 3. Setup IDs in setups_prod.json
    path = "src/dashboard/data/hml/setups_prod.json"
    with open(path, "r", encoding="utf-8") as f:
        setups = json.load(f)
    active_ids = [s['id'] for s in setups if s.get('status') == 'APPROVED']
    print(f"\n[3] JSON Setups: Total {len(setups)}, Active {len(active_ids)}")
    
    # 4. Check decisions
    cur.execute("SELECT COUNT(*) FROM decisions")
    print(f"\n[4] Total Decisions in DB: {cur.fetchone()[0]}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    research_institutional_state()
