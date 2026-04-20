"""
IGTR Blueprint 3.0 - Sovereign Data Schema Migration Script
Executes non-destructive schema migrations for PostgreSQL.
"""
import os
import sqlalchemy
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

def migrate_schemas():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("[FATAL] DATABASE_URL não definida.")
        return
        
    if "sqlite" in db_url:
        print("[FATAL] BLOCK-GATE: SQLite não suporta multiplos schemas estruturais de forma nativa. Use Postgres.")
        return
        
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
        
    engine = create_engine(db_url)
    
    SCHEMAS = [
        "mdm", "market", "quant", "ops", 
        "governance", "delivery", "ai", "evidence"
    ]
    
    # Mapeamento do que estava em public e vai para onde.
    TABLE_MAPPINGS = {
        "evolution_wave_results": "quant",
        "daily_operational_decisions": "ops",
        "decision_records": "ops",
        "dplus1_reviews": "evidence",
        "blueprint_audit_trail": "evidence",
        "delivery_audit": "delivery",
        "feedback_results": "ai",
        "metric_registry": "quant",
        "setups": "quant",
        "setup_versions": "quant",
        "setup_radar_bindings": "quant",
        "execution_configs": "quant",
        "setup_metrics": "quant",
        "metric_contracts": "quant",
        "evolution_waves": "quant",
        "evolution_variants": "quant",
        "ai_request_logs": "ai",
        "pipeline_execution_locks": "ops",
        "decision_runs": "ops",
        "instruments": "market",
        "market_bars": "market",
        "decisions": "ops",
        "ranking_snapshots": "ops",
        "non_trade_rankings": "ops",
        "asset_states": "ops",
        "report_snapshots": "delivery",
        "telegram_deliveries": "delivery",
        "test_runs": "evidence",
        "validation_reports": "evidence",
        "governance_decisions": "governance",
        "system_changes_log": "governance",
        "architecture_decision_records": "governance",
        # Custom tables that might be around
        "operational_incidents": "ops",
        "pipeline_incidents": "ops",
        "gemini_opinions": "ai",
        "evolution_jobs": "ops"
    }

    print("=== [IGTR] SOVEREIGN SCHEMA MIGRATOR ===")
    
    with engine.connect() as conn:
        for sch in SCHEMAS:
            print(f"> Creating schema: {sch}")
            conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {sch}"))
            conn.commit()
            
        for table, schema in TABLE_MAPPINGS.items():
            trans = conn.begin()
            try:
                print(f"> Moving public.{table} -> {schema}.{table}")
                conn.execute(text(f"ALTER TABLE public.{table} SET SCHEMA {schema}"))
                trans.commit()
            except Exception as e:
                trans.rollback()
                if "does not exist" in str(e):
                    print(f"  [SKIP] Table public.{table} not found or already moved.")
                else:
                    print(f"  [WARN] Failed to move {table}: {e}")

    print("=== [IGTR] SCHEMA MIGRATION COMPLETE ===")
    
if __name__ == '__main__':
    migrate_schemas()
