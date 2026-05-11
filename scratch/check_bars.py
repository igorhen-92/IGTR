import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()
with db.get_session() as session:
    res = session.execute(text("SELECT count(*) FROM market.market_bars")).scalar()
    print("Total Market Bars:", res)
    
    res = session.execute(text("SELECT instrument_id, count(*) FROM market.market_bars group by instrument_id")).fetchall()
    print("Bars per instrument:", res)
