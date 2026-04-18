import os
import psycopg2

def run_raw_patch():
    print("="*50)
    print("      IGTR RAW DB PATCHER (Render Support)")
    print("="*50)
    from src.core.database_manager import SovereignDatabaseManager
    db = SovereignDatabaseManager()
    dsn = str(db.engine.url)
    if dsn.startswith("sqlite"):
        import sqlite3
        db_path = dsn.replace("sqlite:///", "")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evolution_jobs (
                id VARCHAR(100) PRIMARY KEY,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                date TIMESTAMP,
                assets_json JSON,
                setup_types_json JSON,
                phases INTEGER,
                scope VARCHAR(200),
                contract_used VARCHAR(100),
                metrics_required_json JSON,
                status VARCHAR(30),
                is_shortlisted BOOLEAN DEFAULT 0
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_incidents (
                incident_id VARCHAR(100) PRIMARY KEY,
                setup_id VARCHAR(100),
                library_name VARCHAR(100),
                root_cause TEXT,
                trade_blocked BOOLEAN,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS gemini_opinions (
                opinion_id VARCHAR(100) PRIMARY KEY,
                setup_id VARCHAR(100),
                prompt_hash VARCHAR(200),
                response TEXT,
                directorate_verdict VARCHAR(50),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS setup_elections (
                election_id VARCHAR(100) PRIMARY KEY,
                setup_id VARCHAR(100),
                is_elected BOOLEAN,
                gpt_reasoning TEXT,
                overall_score FLOAT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cols = {
            "net_profit": "FLOAT DEFAULT 0.0", "profit_per_trade": "FLOAT DEFAULT 0.0",
            "proj_12m": "FLOAT DEFAULT 0.0", "consistency_oos": "FLOAT DEFAULT 0.0",
            "winrate": "FLOAT DEFAULT 0.0", "profit_factor": "FLOAT DEFAULT 0.0",
            "max_drawdown": "FLOAT DEFAULT 0.0", "sharpe": "FLOAT DEFAULT 0.0",
            "expectancy": "FLOAT DEFAULT 0.0", "robustness": "FLOAT DEFAULT 0.0"
        }
        for col, dtype in cols.items():
            try: cursor.execute(f"ALTER TABLE evolution_variants ADD COLUMN {col} {dtype}")
            except Exception: pass
            
        try: cursor.execute("ALTER TABLE blueprint_audit_trail ADD COLUMN version_hash VARCHAR(100);")
        except: pass
        try: cursor.execute("ALTER TABLE blueprint_audit_trail ADD COLUMN previous_audit_id VARCHAR(100);")
        except: pass

        conn.commit()
    else:
        # Postgres raw
        conn = psycopg2.connect(dsn)
        cursor = conn.cursor()
        cursor.execute("""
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
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_incidents (
                incident_id VARCHAR(100) PRIMARY KEY,
                setup_id VARCHAR(100),
                library_name VARCHAR(100),
                root_cause TEXT,
                trade_blocked BOOLEAN DEFAULT TRUE,
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS gemini_opinions (
                opinion_id VARCHAR(100) PRIMARY KEY,
                setup_id VARCHAR(100),
                prompt_hash VARCHAR(200),
                response TEXT,
                directorate_verdict VARCHAR(50),
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS setup_elections (
                election_id VARCHAR(100) PRIMARY KEY,
                setup_id VARCHAR(100),
                is_elected BOOLEAN,
                gpt_reasoning TEXT,
                overall_score FLOAT,
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cols = {
            "net_profit": "FLOAT DEFAULT 0.0", "profit_per_trade": "FLOAT DEFAULT 0.0",
            "proj_12m": "FLOAT DEFAULT 0.0", "consistency_oos": "FLOAT DEFAULT 0.0",
            "winrate": "FLOAT DEFAULT 0.0", "profit_factor": "FLOAT DEFAULT 0.0",
            "max_drawdown": "FLOAT DEFAULT 0.0", "sharpe": "FLOAT DEFAULT 0.0",
            "expectancy": "FLOAT DEFAULT 0.0", "robustness": "FLOAT DEFAULT 0.0"
        }
        for col, dtype in cols.items():
            try: cursor.execute(f"ALTER TABLE evolution_variants ADD COLUMN IF NOT EXISTS {col} {dtype}")
            except Exception: pass
            
        try: cursor.execute("ALTER TABLE blueprint_audit_trail ADD COLUMN IF NOT EXISTS version_hash VARCHAR(100);")
        except: pass
        try: cursor.execute("ALTER TABLE blueprint_audit_trail ADD COLUMN IF NOT EXISTS previous_audit_id VARCHAR(100);")
        except: pass
        conn.commit()

    print("[OK] All columns patched without touching SQLAlchemy models.")

if __name__ == "__main__":
    run_raw_patch()
