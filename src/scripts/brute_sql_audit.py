import os
import sys
import psycopg2
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

def run_brute_audit():
    print("=== [IGTR] INITIALIZING BRUTE SQL AUDIT (Hard Reality) ===")
    load_dotenv()
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("[ERROR] DATABASE_URL NOT FOUND")
        return

    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    queries = {
        "COUNT market_bars": "SELECT COUNT(*) FROM market_bars",
        "TIME LIMITS market_bars": "SELECT MIN(time), MAX(time) FROM market_bars",
        "UNIVERSE market_bars": "SELECT COUNT(DISTINCT instrument_id) FROM market_bars",
        "COUNT ingest_runs": "SELECT COUNT(*) FROM ingest_runs",
        "SAMPLE ingest_runs": "SELECT * FROM ingest_runs ORDER BY id DESC LIMIT 5",
        "COUNT pipeline_runs": "SELECT COUNT(*) FROM pipeline_runs",
        "COUNT decision_runs": "SELECT COUNT(*) FROM decision_runs",
        "COUNT decisions": "SELECT COUNT(*) FROM decisions",
        "COUNT ranking_snapshots": "SELECT COUNT(*) FROM ranking_snapshots",
        "COUNT report_snapshots": "SELECT COUNT(*) FROM report_snapshots",
        "COUNT telegram_deliveries": "SELECT COUNT(*) FROM telegram_deliveries",
        "COUNT positions": "SELECT COUNT(*) FROM positions",
        "COUNT closed_trades": "SELECT COUNT(*) FROM closed_trades",
        "COUNT test_runs": "SELECT COUNT(*) FROM test_runs",
        "COUNT validation_reports": "SELECT COUNT(*) FROM validation_reports",
        "SAMPLE evolution_variants": "SELECT * FROM evolution_variants ORDER BY id DESC LIMIT 5",
        "SAMPLE signals_v3_5": "SELECT * FROM signals_v3_5 ORDER BY id DESC LIMIT 5"
    }

    evidence_log = []
    
    for label, sql in queries.items():
        print(f"\n[QUERY] {label}...")
        try:
            cur.execute(sql)
            cols = [desc[0] for desc in cur.description] if cur.description else []
            rows = cur.fetchall()
            
            evidence_log.append(f"LABEL: {label}")
            evidence_log.append(f"SQL: {sql}")
            evidence_log.append(f"RESULT ({len(rows)} lines):")
            if cols:
                header = " | ".join(cols)
                evidence_log.append(header)
                evidence_log.append("-" * len(header))
            
            for row in rows:
                formatted_row = " | ".join([str(v) for v in row])
                evidence_log.append(formatted_row)
                print(f"    -> {formatted_row[:100]}...")
            
            evidence_log.append("\n" + "="*50 + "\n")
        except Exception as e:
            msg = f"ERROR: {e}"
            print(f"    -> {msg}")
            evidence_log.append(msg)
            conn.rollback()

    # Save to evidence file
    output_path = "evidence/brute_force_sql.txt"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(evidence_log))

    print(f"\n=== [IGTR] BRUTE AUDIT COMPLETED. EVIDENCE SAVED TO: {output_path} ===")
    cur.close()
    conn.close()

if __name__ == "__main__":
    run_brute_audit()
