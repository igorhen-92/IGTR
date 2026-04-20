from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
db = SovereignDatabaseManager()
with db.get_session() as session:
    from sqlalchemy import text
    session.execute(text("UPDATE quant.evolution_variants SET is_shortlisted = true WHERE variant_name LIKE 'V-%'"))
    session.commit()
    print('Atualizados com sucesso!')
