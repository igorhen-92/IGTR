import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../infra/Config/.env')))

from src.core.database_manager import SovereignDatabaseManager
from src.models.setups import Base

db = SovereignDatabaseManager()
engine = db.engine
Base.metadata.create_all(engine)
print("Todas as tabelas do quant foram recriadas/verificadas com sucesso.")
