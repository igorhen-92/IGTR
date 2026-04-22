import os
import sys
from dotenv import load_dotenv

os.chdir('C:\\Projetos\\IGTR')
load_dotenv('infra/Config/.env')

from src.core.database_manager import SovereignDatabaseManager
db = SovereignDatabaseManager()
from src.models.base import Base
# Make sure we import all models so they register on Base
import src.models.setups
import src.models.ops
import src.models.governance

with db.get_session() as s:
    from sqlalchemy import text
    s.execute(text("CREATE SCHEMA IF NOT EXISTS quant"))
    s.execute(text("CREATE SCHEMA IF NOT EXISTS ops"))
    s.commit()
    
Base.metadata.create_all(db.engine)
print('Migrations Applied!')
