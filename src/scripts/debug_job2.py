import os
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

try:
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        job = session.execute(text("SELECT * FROM quant.evolution_jobs ORDER BY id DESC LIMIT 1")).fetchone()
        print("LATEST JOB IN DB:", dict(job._mapping) if job else None)
except Exception as e:
    print("ERROR:", e)
