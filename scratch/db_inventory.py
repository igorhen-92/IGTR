import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import create_engine, text

engine = create_engine(os.environ['DATABASE_URL'])
with engine.connect() as conn:
    for table in ["promotion_criteria", "promoted_setups", "setup_versions", "promotion_waivers", "setup_trades"]:
        print(f"--- {table} ---")
        try:
            cols = conn.execute(text(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table}'")).mappings().all()
            print([c['column_name'] for c in cols])
        except Exception as e:
            print(e)
