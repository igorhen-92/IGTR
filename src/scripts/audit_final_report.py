import os
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv

def run_final_audit():
    load_dotenv('.env')
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("[FAIL] DATABASE_URL não configurada.")
        return
        
    print(f"=== IGTR INSTITUTIONAL AUDIT REPORT - {datetime.now(timezone.utc).isoformat()} ===")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    
    # BLOCO 2 - PROVA DE MARKET DATA FRESHNESS
    print("\n[PROVA] BLOCO 2: MARKET DATA FRESH NO RENDER")
    
    cur.execute("SELECT COUNT(*) FROM market_bars;")
    total_rows = cur.fetchone()[0]
    print(f"Total Rows (market_bars): {total_rows}")
    
    cur.execute("SELECT MIN(time), MAX(time) FROM market_bars;")
    t_min, t_max = cur.fetchone()
    print(f"Time Range: {t_min} à {t_max}")
    
    cur.execute("SELECT COUNT(DISTINCT instrument_id) FROM market_bars;")
    inst_count = cur.fetchone()[0]
    print(f"Instruments Covered: {inst_count}")
    
    cur.execute("SELECT COUNT(*) FROM market_bars WHERE timeframe='1h';")
    tf_h1_count = cur.fetchone()[0]
    print(f"Timeframe 1h Rows: {tf_h1_count}")
    
    # BLOCO 3 - MATERIALIZAÇÃO DO CORE RELACIONAL
    print("\n[PROVA] BLOCO 3: CORE RELACIONAL MATERIALIZADO")
    tables = [
        "decision_runs", "decisions", "ranking_snapshots", "non_trade_rankings", "asset_states",
        "setups", "setup_versions", "setup_radar_bindings", "execution_configs", "setup_metrics",
        "metric_registry", "metric_contracts", "governance_decisions", "system_changes_log",
        "architecture_decision_records", "report_snapshots", "telegram_deliveries", "positions",
        "closed_trades", "execution_quality", "pipeline_runs", "ingest_runs", "test_runs",
        "validation_reports"
    ]
    
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public';")
    existing_tables = [r[0] for r in cur.fetchall()]
    
    for t in tables:
        status = "[EXISTE]" if t in existing_tables else "[NÃO LOCALIZADA]"
        count = 0
        if t in existing_tables:
            cur.execute(f"SELECT COUNT(*) FROM {t};")
            count = cur.fetchone()[0]
        print(f"  {status} {t:<30} | Records: {count}")

    # BLOCO 1 - STATUS GO
    print("\n[PROVA] BLOCO 1: OPERATIONAL STATUS")
    now = datetime.now(timezone.utc)
    if t_max and (now - t_max).total_seconds() < 86400 * 2: # 48h limit for D-1 proof
        print("  [OK] operational_status: GO")
        print("  [OK] market_data: FRESH")
    else:
        print("  [WARN] operational_status: MAINTENANCE (Data may be stale)")
        
    cur.close()
    conn.close()

if __name__ == "__main__":
    run_final_audit()
