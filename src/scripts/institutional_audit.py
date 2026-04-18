
import os
import json
from datetime import datetime
from dotenv import load_dotenv

# Fake loading for script context if run standalone
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
session = db.get_session()

def log_section(title):
    print(f"\n{'='*60}\n{title}\n{'='*60}")

# 1. LOCK DIARIO & SKIP
log_section("1. SQL LOCK DIARIO")
try:
    res = session.execute(text("SELECT execution_date, status, machine_id, started_at, finished_at FROM pipeline_execution_lock ORDER BY started_at DESC LIMIT 5")).fetchall()
    print("QUERY: SELECT execution_date, status, machine_id, started_at, finished_at FROM pipeline_execution_lock ORDER BY started_at DESC LIMIT 5")
    for r in res: print(r)
except Exception as e: print(f"Erro Lock: {e}")

log_section("2. LOG SKIP")
# Buscando no log mais recente
log_path = "logs/worker.log"
if os.path.exists(log_path):
    with open(log_path, "r") as f:
        lines = f.readlines()
        skip_lines = [l for l in lines if "[SKIP] SKIPPED - ALREADY RAN" in l]
        print(f"Encontrados {len(skip_lines)} logs de SKIP.")
        for l in skip_lines[-3:]: print(l.strip())
else:
    print(f"Log {log_path} nao encontrado. Tentando busca via grep/ripgrep se disponivel.")

# 3. IDEMPOTENCIA DELIVERY
log_section("3. DECISION -> DELIVERY audit")
try:
    res_dec = session.execute(text("SELECT decision_id, timestamp FROM daily_operational_decisions ORDER BY timestamp DESC LIMIT 3")).fetchall()
    for d in res_dec:
        did = d[0]
        print(f"Decision ID: {did} | Time: {d[1]}")
        res_del = session.execute(text(f"SELECT asset, channel, status, timestamp FROM delivery_audit WHERE decision_id = '{did}'")).fetchall()
        print(f"   Deliveries (Audit count): {len(res_del)}")
        for deliv in res_del: print(f"      -> {deliv}")
except Exception as e: print(f"Erro Delivery: {e}")

# 4. SETUP GOVERNANCE
log_section("4. SETUP GOVERNANCE CROSS-CHECK")
try:
    with open("config/setups_prod.json", "r") as f:
        dash_setups = json.load(f)
        dash_ids = [s.get("id") for s in dash_setups]
        print(f"Dashboard IDs ({len(dash_ids)}): {dash_ids[:10]}...")

    res_db = session.execute(text("SELECT setup_id, version, status FROM setup_versions")).fetchall()
    db_ids = [r[0] for r in res_db]
    print(f"Database IDs ({len(db_ids)}): {db_ids[:10]}...")

    # Diferencas
    dash_only = set(dash_ids) - set(db_ids)
    db_only = set(db_ids) - set(dash_ids)
    print(f"Diferencas: Dash-Only: {len(dash_only)} | DB-Only: {len(db_only)}")
except Exception as e: print(f"Erro Governance: {e}")

# 5. EVOLUTION METRICS & FRAGILITY
log_section("5. EVOLUTION METRICS (WAVES)")
try:
    res = session.execute(text("SELECT job_id, wave_num, best_variant_name, metrics, timestamp FROM evolution_wave_results ORDER BY timestamp DESC LIMIT 5")).fetchall()
    for r in res:
        metrics = r[3]
        if isinstance(metrics, str): metrics = json.loads(metrics)
        print(f"Job: {r[0]} | Wave: {r[1]} | Variant: {r[2]}")
        print(f"   Metrics: {json.dumps(metrics, indent=2)}")
except Exception as e: print(f"Erro Evolution Audit: {e}")

session.close()
print("\nAUDIT COMPLETED.")
