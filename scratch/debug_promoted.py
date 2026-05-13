import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as session:
    rows = session.execute(text(
        "SELECT version_id, parameters_jsonb, status FROM igtr.setup_versions WHERE status::text LIKE 'PROMOTED%'"
    )).mappings().all()
    
    setups = []
    for r in rows:
        params = r.get("parameters_jsonb", {})
        if isinstance(params, str):
            import json
            params = json.loads(params)
            
        trades = session.execute(text(
            "SELECT net_pnl FROM igtr.setup_trades WHERE version_id = :vid"
        ), {"vid": r["version_id"]}).mappings().all()
        
        net_pnl = sum([float(t["net_pnl"]) for t in trades]) if trades else 0.0
        
        print(net_pnl)
