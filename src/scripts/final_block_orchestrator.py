import os
import json
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv

import sys
sys.path.append(os.getcwd())

def run_final_audit():
    """
    IGTR Final Audit Dossier Orchestrator.
    Consolidates SQL evidence and logs for institutional proof.
    """
    load_dotenv('.env')
    load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', 'infra', 'Config', '.env'))
    db_url = os.getenv('DATABASE_URL')
    
    if not db_url:
        print("[ERROR] DATABASE_URL not found.")
        return

    print("=== [IGTR] INITIALIZING FINAL INSTITUTIONAL AUDIT DOSSIER ===")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    # Tables to Audit
    tables = [
        "market_bars", "ingest_runs", "pipeline_runs", "decision_runs", 
        "decisions", "ranking_snapshots", "report_snapshots", "telegram_deliveries",
        "positions", "closed_trades", "test_runs", "validation_reports",
        "evolution_waves", "evolution_variants", "ai_request_logs",
        "setups", "setup_versions", "setup_metrics", "governance_decisions"
    ]

    report = {
        "audit_timestamp": datetime.now(timezone.utc).isoformat(),
        "database_host": db_url.split("@")[-1].split("/")[0],
        "table_counts": {},
        "brute_force_sql": [],
        "samples": {}
    }

    # 1. Row Counts
    print("\n[Audit] Gathering row counts...")
    for table in tables:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {table};")
            count = cur.fetchone()[0]
            report["table_counts"][table] = count
            print(f"    -> {table}: {count}")
        except:
            conn.rollback()
            report["table_counts"][table] = "ERROR/MISSING"

    # 2. Market Data Freshness Check
    print("\n[Audit] Verifying Freshness Gate...")
    cur.execute("SELECT MIN(time), MAX(time), COUNT(DISTINCT instrument_id) FROM market_bars;")
    min_t, max_t, inst_count = cur.fetchone()
    report["market_data_gate"] = {
        "min_time": min_t.isoformat() if min_t else None,
        "max_time": max_t.isoformat() if max_t else None,
        "instruments": inst_count
    }

    # 3. Last 5 runs per critical table (IDs correlated)
    critical_tables = ["ingest_runs", "evolution_waves", "decision_runs", "ai_request_logs"]
    for table in critical_tables:
        try:
            cur.execute(f"SELECT * FROM {table} ORDER BY id DESC LIMIT 5;")
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            report["samples"][table] = [dict(zip(cols, [str(v) if isinstance(v, datetime) else v for v in row])) for row in rows]
        except:
            conn.rollback()

    # 4. Save Final Dossier
    output_path = os.path.join(os.getcwd(), "evidence", "final_institutional_dossier.json")
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=4, default=str)

    print(f"\n=== [IGTR] AUDIT DOSSIER GENERATED: {output_path} ===")
    cur.close()
    conn.close()

if __name__ == "__main__":
    run_final_audit()
