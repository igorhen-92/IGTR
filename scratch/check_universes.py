import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()
with db.get_session() as session:
    universes = session.execute(text("SELECT id, name FROM market.universes")).fetchall()
    print("Universes:", universes)
    
    if universes:
        for u in universes:
            count = session.execute(text(f"SELECT count(*) FROM market.universe_instruments WHERE universe_id = {u.id}")).scalar()
            print(f"Universe {u.name} has {count} instruments.")
