import os
import json
from dotenv import load_dotenv
from sqlalchemy import text
from datetime import datetime

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager

def seed_evolution_v2():
    print("="*60)
    print("    IGTR MASTER SEED: V2 GO-LIVE EVOLUTION (68 ASSETS)")
    print("="*60)
    
    db = SovereignDatabaseManager()
    
    assets_68 = [
        "ABEV3","ALPA4","AREZO3","ASAI3","AZUL4","B3SA3","BBAS3","BBDC3","BBDC4","BBSE3",
        "BEEF3","BPAC11","BRAP4","BRFS3","BRKM5","CCRO3","CEAB3","CMIG4","COGN3","CPFE3",
        "CPLE6","CRFB3","CSAN3","CSNA3","CVCB3","CYRE3","DIRR3","ELET3","ELET6","EMBR3",
        "ENEV3","ENGI11","EQTL3","EZTC3","FLRY3","GGBR4","GOAU4","GOLL4","HAPV3","HYPE3",
        "IGTI11","ITSA4","ITUB4","JBSS3","KLBN11","LREN3","MGLU3","MRFG3","MRVE3","MULT3",
        "NTCO3","PCAR3","PETR3","PETR4","PETZ3","PRIO3","RADL3","RAIL3","RDOR3","RENT3",
        "SANB11","SBSP3","SLCE3","SMTO3","SUZB3","TAEE11","VALE3","WEGE3"
    ]
    
    # Validação do Slice 68
    assets_68 = assets_68[:68]
    
    with db.get_session() as session:
        # Zera Jobs Antigos da V1 / Mocks
        session.execute(text("UPDATE evolution_jobs SET status = 'CANCELLED' WHERE status IN ('PENDING', 'PROCESSING')"))
        
        # Insere Job Monstro
        assets_json = json.dumps({"assets": assets_68})
        types_json = json.dumps({"types": ["SWING_CORE", "B3_15K_CAPITAL"]})
        
        session.execute(text("""
            INSERT INTO evolution_jobs (id, assets_json, setup_types_json, contract_used, phases, status)
            VALUES (:id, :a_json, :t_json, :c_used, :ph, 'PENDING')
        """), {
            "id": __import__('uuid').uuid4().hex,
            "a_json": assets_json,
            "t_json": types_json,
            "c_used": "CONTRACT_SETUP_EVOLUTION_4PHASE_V2",
            "ph": 4
        })
        
        session.commit()
    
    print(f"[{datetime.now()}] [SEEDER] Injeção Concluída.")
    print(f"    - Base: {len(assets_68)} Ativos Ibovespa.")
    print(f"    - Contrato: CONTRACT_SETUP_EVOLUTION_4PHASE_V2")
    print(f"    - Jobs antigos V1 foram suprimidos (CANCELLED).")
    print(f"    -> DATABASE RENDER AGUARDA O WORKER LOCAL.")
    print("="*60)

if __name__ == "__main__":
    seed_evolution_v2()
