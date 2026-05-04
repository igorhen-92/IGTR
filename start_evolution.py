import json
from dotenv import load_dotenv
load_dotenv('infra/Config/.env')

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()

with db.get_session() as session:
    assets = [
        "VALE3.SA", "PETR4.SA", "ITUB4.SA", "BBDC4.SA", "B3SA3.SA", "ABEV3.SA", "WEGE3.SA", "RENT3.SA", 
        "ELET3.SA", "BBAS3.SA", "RADL3.SA", "SUZB3.SA", "BPAC11.SA", "EQTL3.SA", "CSNA3.SA", "PRIO3.SA", 
        "JBSS3.SA", "GGBR4.SA", "LREN3.SA", "RDOR3.SA", "HAPV3.SA", "RAIL3.SA", "VIVT3.SA", "SBSP3.SA",
        "CPLE6.SA", "CMIG4.SA", "TOTS3.SA", "KLBN11.SA", "ENEV3.SA", "EGIE3.SA", "CCRO3.SA", "VAMO3.SA",
        "ASAI3.SA", "CSAN3.SA", "BRFS3.SA", "ARZZ3.SA", "CYRE3.SA", "MULT3.SA", "TAEE11.SA", "CPFE3.SA",
        "CRFB3.SA", "SMTO3.SA", "EMBR3.SA", "YDUQ3.SA", "ALPA4.SA", "NTCO3.SA", "CVCB3.SA", "TIMS3.SA",
        "GOAU4.SA", "UGPA3.SA", "MGLU3.SA", "MRVE3.SA", "MRFG3.SA", "BEEF3.SA", "PCAR3.SA", "QUAL3.SA",
        "USIM5.SA", "BRAP4.SA", "SOMA3.SA", "DXCO3.SA", "AZUL4.SA", "GOLL4.SA", "PETZ3.SA", "CASH3.SA",
        "LWSA3.SA", "VIIA3.SA", "AMER3.SA", "CIEL3.SA"
    ]
    
    print(f"Lançando Rodada de Evolução para {len(assets)} Ativos...")
    
    # 4 fases, 10 variantes por padrão (Contrato Oficial)
    payload = json.dumps({"assets": assets, "variants_per_phase": 10})
    
    session.execute(text("""
        INSERT INTO quant.evolution_jobs (status, assets_json, setup_types_json, phases) 
        VALUES ('PENDING', :payload, '{}', 4)
    """), {"payload": payload})
    
    session.commit()
    print("Fila Oficial (Contrato Completo: 68 Ativos | 4 Fases | 10 Variantes) inserida com sucesso no Render!")
