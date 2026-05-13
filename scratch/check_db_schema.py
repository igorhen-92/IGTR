import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    print("--- CHECKING DB TABLES ---")
    tables = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'igtr'")).fetchall()
    table_names = [t[0] for t in tables]
    print(f"Tables in 'igtr' schema: {table_names}")

    # Check metric_snapshots
    if 'metric_snapshots' in table_names:
        print("metric_snapshots exists.")
    else:
        print("metric_snapshots DOES NOT EXIST.")
        
    if 'setup_trades' in table_names:
        print("setup_trades exists.")
    else:
        print("setup_trades DOES NOT EXIST.")
        
    print("\n--- CHECKING MIGRATIONS ---")
    try:
        migrations = conn.execute(text("SELECT * FROM alembic_version")).fetchall()
        print(f"Migrations applied: {migrations}")
    except Exception as e:
        print(f"Error checking alembic_version: {e}")

