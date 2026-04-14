import os
from sqlalchemy import create_engine, text

db_url = os.getenv("DATABASE_URL")
engine = create_engine(db_url)
with engine.connect() as conn:
    print("\n--- Columns in signal_results ---")
    res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'signal_results'"))
    for r in res:
        print(r[0])
    
    print("\n--- Columns in score_results ---")
    res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'score_results'"))
    for r in res:
        print(r[0])

    print("\n--- Columns in advisory_results ---")
    res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'advisory_results'"))
    for r in res:
        print(r[0])
