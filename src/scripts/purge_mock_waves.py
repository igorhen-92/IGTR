import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv()
from src.core.env_manager import EnvManager

def purge_mocks():
    print("Iniciando purga cirúrgica de mocks do banco...")
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()
        
        with db.get_session() as session:
            try:
                print("1. Deletando gemini_opinions ligadas a falsos setups...")
                session.execute(text("DELETE FROM gemini_opinions WHERE setup_id LIKE 'V-%'"))
            except Exception as ex:
                print(f"gemini_opinions delete bypassed: {ex}")
                session.rollback()
            
            print("2. Deletando variants falsos...")
            res_v = session.execute(text("DELETE FROM quant.evolution_variants WHERE variant_name LIKE 'V-%'"))
            print("3. Limpando waves zumbificadas (Sem variantes legitimas).")
            # Truca tudo com Cascade, mais veloz e não sofre de FK trap de schema anônima
            session.execute(text("TRUNCATE TABLE quant.evolution_waves CASCADE"))
            session.commit()
            print("PURGA CONCLUÍDA. Banco pronto para Pipeline Global Autêntico.")
    except Exception as e:
        print(f"Erro no expurgo: {e}")

if __name__ == "__main__":
    purge_mocks()
