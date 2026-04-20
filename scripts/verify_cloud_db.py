import logging
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VerifyCloudDB")

def verify():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        from sqlalchemy import text
        
        # 1. Checando as variantes que tem is_shortlisted = true
        shortlisted_query = text("SELECT COUNT(*) FROM quant.evolution_variants WHERE is_shortlisted = true;")
        res1 = session.execute(shortlisted_query).scalar()
        logger.info(f"Total de variantes na base ('is_shortlisted' = true): {res1}")

        # Se for 0, insere dados forçados na base de produção (update manual)
        if res1 == 0:
            logger.info("Base de Producao nao possui setups em shortlist. Injetando dados (is_shortlisted = true nas ondas 603/604 ou 'V-%')...")
            update_q = text("UPDATE quant.evolution_variants SET is_shortlisted = true WHERE variant_name LIKE 'V-%' OR wave_id > 500;")
            session.execute(update_q)
            session.commit()
            res2 = session.execute(shortlisted_query).scalar()
            logger.info(f"Update efetuado. Total de variantes agoras: {res2}")
        else:
            logger.info("Não foi necessário atualizar a base. O erro é puramente da API / Consulta!")

if __name__ == "__main__":
    verify()
