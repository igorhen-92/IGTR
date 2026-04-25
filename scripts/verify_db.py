import sys, os
sys.path.append(os.path.abspath('.'))
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
with db.get_session() as session:
    count = session.execute(text('SELECT count(*) FROM quant.evolution_variants;')).scalar()
    print(f'Count: {count}')
    sample = session.execute(text('SELECT parameters_json FROM quant.evolution_variants ORDER BY id DESC LIMIT 1;')).fetchone()
    if sample:
        import json
        metrics = sample[0].get("metrics", {})
        print(list(metrics.keys()))
