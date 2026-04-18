
import os
import json
from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
session = db.get_session()

def audit():
    print("--- 1. SQL LOCK DIARIO ---")
    query = "SELECT execution_date, status, machine_id, started_at FROM pipeline_execution_lock ORDER BY started_at DESC LIMIT 5"
    res = session.execute(text(query)).fetchall()
    print(f"QUERY: {query}")
    for r in res: print(r)

    print("\n--- 2. IDEMPOTENCIA DELIVERY ---")
    query = "SELECT decision_id, timestamp FROM daily_operational_decisions ORDER BY timestamp DESC LIMIT 3"
    decisions = session.execute(text(query)).fetchall()
    for d in decisions:
        did = d[0]
        print(f"Decision: {did} @ {d[1]}")
        q_del = f"SELECT asset, channel, status FROM delivery_audit WHERE decision_id = '{did}'"
        deliveries = session.execute(text(q_del)).fetchall()
        print(f"   Deliveries: {len(deliveries)}")
        for deliv in deliveries: print(f"      -> {deliv}")

    print("\n--- 3. SETUP GOVERNANCE DB ---")
    try:
        query = "SELECT setup_id, version, status FROM setup_versions"
        setups = session.execute(text(query)).fetchall()
        for s in setups: print(s)
    except Exception as e:
        print(f"Erro setup_versions: {e}")

    session.close()

if __name__ == "__main__":
    audit()
