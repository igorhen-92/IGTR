import os
import sys
import json
import uuid
from datetime import datetime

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
    
    if dsn.startswith("sqlite"):
        import sqlite3
        # Extract path from sqlite:///...
        db_path = dsn.replace("sqlite:///", "")
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        sql = """
            INSERT INTO evolution_jobs 
            (id, date, assets_json, setup_types_json, phases, scope, contract_used, metrics_required_json, status, is_shortlisted)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            job_id, datetime.now(), json.dumps({"assets": ativos}), 
            json.dumps({"types": ["TREND_FOLLOWING", "MEAN_REVERSION"]}), 4, 
            "DEEP_REINFORCEMENT_RUN_68A_10V", "EVOL_CONTRACT_V1.5", 
            json.dumps({"metrics": ["net_profit", "winrate", "profit_factor"]}), "PENDING", 0
        )
        cur.execute(sql, params)
        conn.commit()
    else:
        import psycopg2
        conn = psycopg2.connect(dsn)
        cur = conn.cursor()
        sql = """
            INSERT INTO evolution_jobs 
            (id, date, assets_json, setup_types_json, phases, scope, contract_used, metrics_required_json, status, is_shortlisted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            job_id, datetime.now(), json.dumps({"assets": ativos}), 
            json.dumps({"types": ["TREND_FOLLOWING", "MEAN_REVERSION"]}), 4, 
            "DEEP_REINFORCEMENT_RUN_68A_10V", "EVOL_CONTRACT_V1.5", 
            json.dumps({"metrics": ["net_profit", "winrate", "profit_factor"]}), "PENDING", False
        )
        cur.execute(sql, params)
        conn.commit()
        
    print(f"[OK] SQL BRUTO EXECUTADO E PERSISTIDO.")
    print(f"| Scope: {len(ativos)} Ativos, 10 Variacoes, 4 Fases")
    print("\n>>> Disparando o Node de Processamento Pesado Local Antigravity...\n")
    
    import subprocess
    # Run the slave specifically bypassing SQLAlchemy imports if needed, but Slave uses SQLAlchemy safely.
    subprocess.run([sys.executable, "src/workers/evolution_slave.py"], env=dict(os.environ, PYTHONPATH="."))

if __name__ == "__main__":
    trigger_raw_job()
