import json
import os
from dotenv import load_dotenv

# Carrega o .env da pasta de infraestrutura do Render
load_dotenv('infra/Config/.env')

from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
with db.get_session() as session:
    payload = json.dumps({"assets": ["PETR4.SA", "VALE3.SA", "ITUB4.SA"]})
    session.execute(text("INSERT INTO quant.evolution_jobs (status, assets_json) VALUES ('PENDING', :payload)"), {"payload": payload})
    session.commit()
    print("Job inserido com sucesso!")
