import os
import json
from dotenv import load_dotenv
load_dotenv('infra/Config/.env')

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()

with db.get_session() as session:
    print("Dropando tabela antiga evolution_jobs se existir (para reset do V-CORE)...")
    session.execute(text("DROP TABLE IF EXISTS quant.evolution_jobs CASCADE"))
    
    print("Criando tabela quant.evolution_jobs (V-CORE Schema)...")
    session.execute(text("""
        CREATE TABLE quant.evolution_jobs (
            id SERIAL PRIMARY KEY,
            status VARCHAR(50) DEFAULT 'PENDING',
            assets_json JSONB,
            setup_types_json JSONB,
            contract_used VARCHAR(255),
            phases INTEGER DEFAULT 4,
            current_asset VARCHAR(100),
            completed_variants INTEGER DEFAULT 0,
            total_variants INTEGER DEFAULT 0,
            last_heartbeat TIMESTAMP
        )
    """))
    
    print("Inserindo o Smoke Run: PETR4, VALE3, ITUB4...")
    payload = json.dumps({"assets": ["PETR4.SA", "VALE3.SA", "ITUB4.SA"]})
    session.execute(text(
        "INSERT INTO quant.evolution_jobs (status, assets_json, setup_types_json) VALUES ('PENDING', :payload, '{}')"
    ), {"payload": payload})
    
    session.commit()
    print("Patch de Banco de Dados aplicado e fila inserida com sucesso!")
