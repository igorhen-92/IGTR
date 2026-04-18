import os
import sys

sys.path.append(os.getcwd())
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

def force_db_patch():
    print("Patching Database for EvolutionJob and Dashboard Metrics...")
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # Create evolution_jobs table
        session.execute(text("""
            CREATE TABLE IF NOT EXISTS evolution_jobs (
                id VARCHAR(100) PRIMARY KEY,
                created_at TIMESTAMP WITH TIME ZONE,
                updated_at TIMESTAMP WITH TIME ZONE,
                date TIMESTAMP WITH TIME ZONE,
                assets_json JSON,
                setup_types_json JSON,
                phases INTEGER,
                scope VARCHAR(200),
                contract_used VARCHAR(100),
                metrics_required_json JSON,
                status VARCHAR(30),
                is_shortlisted BOOLEAN DEFAULT FALSE
            )
        """))
        
        # Add columns to evolution_variants if they don't exist
        cols = {
            "net_profit": "FLOAT DEFAULT 0.0",
            "profit_per_trade": "FLOAT DEFAULT 0.0",
            "proj_12m": "FLOAT DEFAULT 0.0",
            "consistency_oos": "FLOAT DEFAULT 0.0",
            "winrate": "FLOAT DEFAULT 0.0",
            "profit_factor": "FLOAT DEFAULT 0.0",
            "max_drawdown": "FLOAT DEFAULT 0.0",
            "sharpe": "FLOAT DEFAULT 0.0",
            "expectancy": "FLOAT DEFAULT 0.0",
            "robustness": "FLOAT DEFAULT 0.0"
        }
        
        for col, dtype in cols.items():
            try:
                session.execute(text(f"ALTER TABLE evolution_variants ADD COLUMN IF NOT EXISTS {col} {dtype}"))
            except Exception as e:
                pass # Ignorar se der erro
                
        # Handle the sv.version_hash error from past blueprint runs (blueprint_audit_trail)
        try:
            session.execute(text("ALTER TABLE blueprint_audit_trail ADD COLUMN IF NOT EXISTS version_hash VARCHAR(100);"))
        except Exception: pass
        
        try:
            session.execute(text("ALTER TABLE blueprint_audit_trail ADD COLUMN IF NOT EXISTS previous_audit_id VARCHAR(100);"))
        except Exception: pass
        
        session.commit()
    print("Done")

if __name__ == "__main__":
    force_db_patch()
