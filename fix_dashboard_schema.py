import json
from dotenv import load_dotenv
load_dotenv('infra/Config/.env')

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()

with db.get_session() as session:
    print("Atualizando schema da tabela evolution_jobs para o Dashboard UI...")
    
    # Tentando adicionar colunas, ignorando erros se ja existirem
    try: session.execute(text("ALTER TABLE quant.evolution_jobs ADD COLUMN progress_pct INTEGER DEFAULT 0"))
    except: pass
    
    try: session.execute(text("ALTER TABLE quant.evolution_jobs ADD COLUMN current_phase INTEGER DEFAULT 1"))
    except: pass
    
    try: session.execute(text("ALTER TABLE quant.evolution_jobs ADD COLUMN promoted_variants INTEGER DEFAULT 0"))
    except: pass
    
    try: session.execute(text("ALTER TABLE quant.evolution_jobs ADD COLUMN log_message TEXT"))
    except: pass
    
    session.commit()
    print("Schema do Dashboard restaurado!")
