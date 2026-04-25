import json
import time
import os
import csv
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

EVIDENCE_FILE = os.path.join("C:\\Projetos\\IGTR", "evidence", "evolution_decisions.csv")
ALL_ASSETS = [
    "WIN$N", "WDO$N", "PETR4", "VALE3", "ITUB4", "BBDC4", "ABEV3", "B3SA3", "BBAS3", "WEGE3",
    "ELET3", "SUZB3", "RENT3", "PRIO3", "RADL3", "UGPA3", "EQTL3", "SBSP3", "CMIG4", "LREN3",
    "GGBR4", "CSAN3", "VIVT3", "HYPE3", "CCRO3", "CPFE3", "KLBN11", "TIMS3", "ENEV3", "EGIE3",
    "BRFS3", "JBSS3", "MGLU3", "LIGT3", "EMBR3", "CSNA3", "CYRE3", "YDUQ3", "COGN3", "TOTS3",
    "GOLL4", "AZUL4", "CVCB3", "MULT3", "IGTI11", "BRML3", "ALPA4", "VVAR3", "NTCO3", "LWSA3",
    "CASH3", "BPAC11", "BBSE3", "IRBR3", "CIEL3", "QUAL3", "SULA11", "FLRY3", "PSSA3", "TRPL4",
    "TAEE11", "CPLE6", "CMIN3", "ASAI3", "CRFB3", "PCAR3", "MRFG3", "BEEF3"
]

def get_promoted_counts():
    """Lê o arquivo de evidências físicas (SSOT) e retorna as aprovações por ativo."""
    counts = {a: 0 for a in ALL_ASSETS}
    if not os.path.exists(EVIDENCE_FILE):
        return counts
        
    with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["decisao"] == "PROMOTED":
                asset = row["ativo"]
                if asset in counts:
                    counts[asset] += 1
    return counts

def run_endless_queue():
    print(f"[{datetime.now()}] Iniciando ENDLESS EVOLUTION QUEUE")
    print(f"[{datetime.now()}] META: 10 Setups PROMOTED em 20 Ativos (Real Backtest)")
    
    db = SovereignDatabaseManager()
    
    while True:
        counts = get_promoted_counts()
        
        # Filtra ativos que bateram a meta de 10 setups
        completed_assets = [a for a, c in counts.items() if c >= 10]
        
        print(f"[{datetime.now()}] STATUS DA META: {len(completed_assets)}/20 Ativos Completos.")
        
        if len(completed_assets) >= 20:
            print(f"[{datetime.now()}] >>> SUCESSO ABSOLUTO! META ATINGIDA. <<<")
            print(f"Ativos Concluídos: {completed_assets}")
            break
            
        # Pega os próximos ativos que ainda não bateram a meta
        pending_assets = [a for a in ALL_ASSETS if counts[a] < 10]
        
        with db.get_session() as s:
            # Verifica se já existe um job rodando para não atolar o DB
            res = s.execute(text("SELECT COUNT(1) FROM evolution_jobs WHERE status IN ('PENDING', 'PROCESSING')")).scalar()
            
            if res == 0:
                # Injeta um lote de 5 ativos na fila de forma RANDÔMICA para espalhar
                # a análise entre todos os 68 ativos de forma justa
                import random
                lote = random.sample(pending_assets, min(5, len(pending_assets)))
                print(f"[{datetime.now()}] Injetando Lote na Fila PM2: {lote}")
                
                job_payload = {
                    "assets": lote,
                    "contract": "ENDLESS_QUEUE",
                    "phases": 4,
                    "variants_per_phase": 10
                }
                
                import uuid
                job_id = uuid.uuid4().hex
                s.execute(text("""
                    INSERT INTO evolution_jobs (id, status, assets_json, setup_types_json, contract_used, phases, total_variants, completed_variants)
                    VALUES (:id, 'PENDING', :assets, :types, 'ENDLESS_QUEUE', 4, 200, 0)
                """), {"id": job_id, "assets": json.dumps(job_payload), "types": json.dumps({"types":["TREND"]})})
                s.commit()
            else:
                print(f"[{datetime.now()}] Aguardando Cluster PM2 processar fila atual...")
                
        # Aguarda 60 segundos antes de verificar novamente
        time.sleep(60)

if __name__ == "__main__":
    run_endless_queue()
