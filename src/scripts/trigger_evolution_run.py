import os
import sys
import json
import uuid
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()
from src.core.env_manager import EnvManager

# Script Raw Bypassing SQLAlchemy Metadata loops and providing Raw SQL Proofs
def trigger_raw_job():
    print("="*60)
    print("      IGTR RENDER-BRAIN - EVOLUTION JOB GENERATOR")
    print("="*60)
    
    ativos = ["B3SA3", "PETR4", "VALE3", "ITUB4", "BBDC4", "BBAS3", "ABEV3", "RENT3", "WEGE3", "EQTL3", 
              "SUZB3", "BPAC11", "RADL3", "JBSS3", "LREN3", "CSAN3", "VIVT3", "BBSE3", "HYPE3", "SBSP3",
              "ENEV3", "CMIG4", "TOTS3", "EGIE3", "RAIL3", "KLBN11", "CPLE6", "TIMS3", "CCRO3", "BRFS3",
              "UGPA3", "CSNA3", "CPFE3", "NTCO3", "MULT3", "VAMO3", "ASAI3", "MGLU3", "YDUQ3", "LIGT3",
              "AMER3", "CVCB3", "VIIA3", "GOLL4", "AZUL4", "MRVE3", "CYRE3", "EZTC3", "DIRR3", "JHSF3",
              "BRML3", "IGTI11", "ALPA4", "SOMA3", "ANIM3", "CASH3", "MEAL3", "POMO4", "RAPT4", "TEND3",
              "TRPL4", "ARZZ3", "DXCO3", "FLRY3", "MDIA3", "ODPV3", "SMTO3", "VULC3"]
              
    job_id = f"JOB-EVOL-{datetime.now().strftime('%Y%m%d%H%M')}-{str(uuid.uuid4())[:8].upper()}"
    
    from src.core.database_manager import SovereignDatabaseManager
    db = SovereignDatabaseManager()
    dsn = str(db.engine.url)
    
    print(f"\n[EXEC] Raw SQL Insertion for Render-Brain Job: {job_id}")
    
    with db.get_session() as session:
        from sqlalchemy import text
        
        # Garante estrutura
        session.execute(text("""
            CREATE TABLE IF NOT EXISTS evolution_jobs (
                id VARCHAR(255) PRIMARY KEY,
                date TIMESTAMP,
                assets_json JSONB,
                setup_types_json JSONB,
                phases INTEGER,
                scope VARCHAR(255),
                contract_used VARCHAR(255),
                metrics_required_json JSONB,
                status VARCHAR(50),
                is_shortlisted BOOLEAN
            )
        """))
        
        sql = text("""
            INSERT INTO evolution_jobs 
            (id, date, assets_json, setup_types_json, phases, scope, contract_used, metrics_required_json, status, is_shortlisted)
            VALUES (:id, :dt, :ast, :typ, :phs, :scp, :ctr, :mtr, :sts, :ish)
        """)
        session.execute(sql, {
            "id": job_id, "dt": datetime.now(), "ast": json.dumps({"assets": ativos}),
            "typ": json.dumps({"types": ["TREND_FOLLOWING", "MEAN_REVERSION"]}), "phs": 4,
            "scp": "DEEP_REINFORCEMENT_RUN_68A_10V", "ctr": "EVOL_CONTRACT_V1.5",
            "mtr": json.dumps({"metrics": ["net_profit", "winrate", "profit_factor"]}), "sts": "PENDING", "ish": False
        })
        session.commit()
        
    print(f"[OK] SQL BRUTO EXECUTADO E PERSISTIDO.")
    print(f"| Scope: {len(ativos)} Ativos, 10 Variacoes, 4 Fases")
    print("\n>>> Disparando o Node de Processamento Pesado Local Antigravity em Background...\n")
    
    # Job de slave desabilitado temporariamente até finalização do blueprint unificado
    # subprocess.Popen(
    #     [sys.executable, "src/workers/evolution_slave.py"],
    #     env=dict(os.environ, PYTHONPATH="."),
    #     creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
    # )
    print("[INFO] Trabalhador assíncrono (slave) desabilitado no momento. Nenhuma pop-up ou background job será criado.")
    
if __name__ == "__main__":
    trigger_raw_job()
