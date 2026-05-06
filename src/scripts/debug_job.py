from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
db = SovereignDatabaseManager()
with db.get_session() as session:
    job = session.execute(text("SELECT id, status, message FROM ops.evolution_jobs ORDER BY id DESC LIMIT 1")).fetchone()
    print("Latest Job:", job)
