import os, sys
sys.path.append(os.path.abspath(os.path.join('.', '')))
from dotenv import load_dotenv
load_dotenv('infra/Config/.env')
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
with db.get_session() as session:
    res = session.execute(text("SELECT column_name FROM information_schema.columns WHERE table_schema='market' AND table_name='market_bars'")).fetchall()
    print([r[0] for r in res])
