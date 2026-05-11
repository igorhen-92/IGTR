import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

db = SovereignDatabaseManager()
with db.get_session() as session:
    session.execute(text("TRUNCATE TABLE igtr.setup_mutation_jobs CASCADE"))
    session.commit()
    print("Truncated setup_mutation_jobs")
