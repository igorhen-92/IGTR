import os
import json
import psycopg2
from dotenv import load_dotenv

def prove_mismatch():
    print("=== [IGTR] MISMATCH AUDIT: SETUP vs SIGNALS ===")
    load_dotenv()
    
    # 1. DB Signals
    db_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    cur.execute("SELECT DISTINCT sinal_metodo FROM signals_v3_5 ORDER BY sinal_metodo")
    db_signals = [r[0] for r in cur.fetchall()]
    
    # 2. setups_prod.json
    path = "src/dashboard/data/hml/setups_prod.json"
    with open(path, "r", encoding="utf-8") as f:
        setups = json.load(f)
    
    active_setups = [s['id'] for s in setups if s.get('status') == 'APPROVED']
    
    print(f"\n[DB] Unique signals in signals_v3_5 ({len(db_signals)}):")
    for s in db_signals: print(f"  - {s}")
    
    print(f"\n[JSON] Active setups in setups_prod.json ({len(active_setups)}):")
    # print first 5
    for s in active_setups[:5]: print(f"  - {s}")
    print("  ...")
    
    # 3. Cross Reference
    matched = [s for s in active_setups if s in db_signals]
    missing_signals = [s for s in active_setups if s not in db_signals]
    orphaned_signals = [s for s in db_signals if s not in active_setups]
    
    print(f"\n[CROSS] RESULTS:")
    print(f"  - Setups with match: {len(matched)}")
    print(f"  - Setups missing signals: {len(missing_signals)}")
    print(f"  - Signals without setups: {len(orphaned_signals)}")
    
    if matched:
        print("\n[MATCHED SAMPLE]:")
        for m in matched[:5]: print(f"  - {m}")
    else:
        print("\n[CRITICAL] ZERO MATCHES DETECTED.")
        
    cur.close()
    conn.close()

if __name__ == "__main__":
    prove_mismatch()
