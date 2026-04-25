import os, sys
sys.path.append(os.path.abspath(os.path.join('.', '')))
from dotenv import load_dotenv
load_dotenv('infra/Config/.env')
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
with db.get_session() as session:
    res = session.execute(text("SELECT table_schema, table_name, pg_size_pretty(pg_total_relation_size('\"'||table_schema||'\"' || '.' || '\"'||table_name||'\"')) AS size FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog', 'information_schema')")).fetchall()
    
    for r in res:
        print(f"{r[0]}.{r[1]} -> {r[2]}")
