import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    print("--- QUARANTINING SETUP ---")
    try:
        # Check if ENUM allows this status, if not we alter the ENUM
        # But wait, it's a custom ENUM 'setupstate'.
        # Let's add the new state to the ENUM if it doesn't exist.
        conn.execute(text("ALTER TYPE setupstate ADD VALUE IF NOT EXISTS 'PROMOTION_QUARANTINED'"))
        conn.commit()
    except Exception as e:
        print(f"Error altering ENUM: {e}")
        conn.rollback()

    try:
        conn.execute(text("UPDATE igtr.setup_versions SET status = 'PROMOTION_QUARANTINED' WHERE version_id = 'v1.2.3-ITUB4'"))
        conn.commit()
        print("Setup v1.2.3-ITUB4 quarantined.")
    except Exception as e:
        print(f"Error updating setup: {e}")
        conn.rollback()
