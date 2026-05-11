import os
import sys
from dotenv import load_dotenv
from sqlalchemy import text

# Configure paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv('.env')

from src.core.database_manager import SovereignDatabaseManager
from src.services.ingestion.ingestion_manager import IngestionManager
from src.models.market import Instrument

def main():
    print("Iniciando Resgate de Market Data...")
    db = SovereignDatabaseManager()
    ing_manager = IngestionManager()
    
    with db.get_session() as session:
        instruments = session.query(Instrument).filter(Instrument.asset_class == "STOCK").all()
        if not instruments:
            print("Nenhum instrumento encontrado na tabela market.instruments. Abortando.")
            return
        
        print(f"Buscando Market Data para {len(instruments)} instrumentos em escopo...")
        results = ing_manager.run_institutional_sync(instruments, session)
        print("Resultado do Resgate:", results)

if __name__ == "__main__":
    main()
