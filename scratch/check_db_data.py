import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()
with db.get_session() as session:
    res = session.execute(text("SELECT id, code, name FROM market.markets")).fetchall()
    print("Markets:", res)
    
    res = session.execute(text("SELECT id, ticker, market_id FROM market.instruments limit 10")).fetchall()
    print("Instruments:", res)
