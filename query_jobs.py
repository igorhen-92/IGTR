from dotenv import load_dotenv
load_dotenv('infra/Config/.env')
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
import json

db = SovereignDatabaseManager()
with db.get_session() as session:
    row = session.execute(text("SELECT status, progress_pct, completed_variants, total_variants, current_asset, log_message FROM quant.evolution_jobs ORDER BY id DESC LIMIT 1")).fetchone()
    print("Status:", row[0])
    print("Progress:", row[1], "%")
    print("Completed Variants:", row[2], "/", row[3])
    print("Current Asset:", row[4])
    print("Log:", row[5])
