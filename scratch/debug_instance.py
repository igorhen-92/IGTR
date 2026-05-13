import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    rows = conn.execute(text("SELECT instance_id FROM igtr.setup_instances LIMIT 1")).mappings().all()
    print([dict(r) for r in rows])
