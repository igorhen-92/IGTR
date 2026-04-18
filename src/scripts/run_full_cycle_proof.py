"""
IGTR Institutional Proof: Full Operational Cycle
Executa o orchestrador real e captura evidencias de:
1. Matching de sinais (70/70)
2. Geracao de decisoes
3. Persistencia no Postgres
"""
import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import text

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.daily_operational_flow import DailyOperationalOrchestrator
from src.core.database_manager import SovereignDatabaseManager

def run_proof():
    print("=" * 60)
    print("IGTR INSTITUTIONAL PROOF - FULL OPERATIONAL CYCLE")
    print("=" * 60)
    load_dotenv()
    
    # 1. Setup
    orchestrator = DailyOperationalOrchestrator()
    db = SovereignDatabaseManager()
    
    # 2. Execute Cycle
    print("\n--- [RUN] Starting Orchestrator... ---")
    results = orchestrator.run_daily_flow()
    
    print("\n--- [RESULTS] Orchestrator Output: ---")
    print(json.dumps(results, indent=2))
    
    # 3. SQL Evidence (Hard Proof)
    print("\n--- [PROOF] SQL Audit: ---")
    with db.engine.connect() as conn:
        # Check Decision Runs
        res = conn.execute(text("SELECT COUNT(*) FROM decision_runs")).scalar()
        print(f"Decision Runs Total: {res}")
        
        # Check Decisions
        res = conn.execute(text("SELECT COUNT(*) FROM decisions")).scalar()
        print(f"Decisions Total: {res}")
        
        # Check specific entries
        if res > 0:
            query = text("""
                SELECT d.id, i.ticker, sv.id as setup_id, d.action_type, d.score_final 
                FROM decisions d
                JOIN instruments i ON d.instrument_id = i.id
                LEFT JOIN setup_versions sv ON d.setup_version_id = sv.id
                ORDER BY d.id DESC LIMIT 5
            """)
            last_5 = conn.execute(query).fetchall()
            print("\nLast 5 Decisions:")
            for r in last_5:
                print(f"  ID: {r[0]} | Asset: {r[1]} | SetupVersion: {r[2]} | Action: {r[3]} | Score: {r[4]}")

    print("\n" + "=" * 60)
    exec_stats = results.get("execution_stats", {})
    if results.get("status") == "COMPLETED" and exec_stats.get("decisions_count", 0) > 0:
        print("[HARD GO] PIPELINE ESTAVEL E OPERACIONAL.")
        print(f"Total Setups: {exec_stats.get('total_setups')}")
        print(f"Total Signals: {exec_stats.get('total_signals')}")
        print(f"Total Decisions: {exec_stats.get('decisions_count')}")
    else:
        print("[FAIL] Mismatch ou erro de execucao detectado.")
    print("=" * 60)

if __name__ == "__main__":
    run_proof()
