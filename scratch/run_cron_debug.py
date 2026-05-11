import os
import sys
from dotenv import load_dotenv

load_dotenv()
print('DATABASE_URL is set:', 'DATABASE_URL' in os.environ)

try:
    from src.core.daily_operational_flow import DailyOperationalOrchestrator
    orchestrator = DailyOperationalOrchestrator()
    print('Starting run_daily_flow()...')
    
    # We will try to run the block 0 validation directly just to prove the DB connection
    orchestrator.validate_env_variables_block_0()
    
    # We won't run the full flow if it hangs, but let's test db connection directly:
    from src.core.database_manager import SovereignDatabaseManager
    from sqlalchemy import text
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        res = session.execute(text('SELECT 1')).scalar()
        print('Postgres Connection Test (SELECT 1):', res)
        
        # Test market bars
        try:
            bars_count = session.execute(text('SELECT count(*) FROM market.market_bars')).scalar()
            max_time = session.execute(text('SELECT MAX(time) FROM market.market_bars')).scalar()
            print('market_bars count:', bars_count)
            print('market_bars max_time:', max_time)
        except Exception as e:
            print('market.market_bars error:', e)
            
except Exception as e:
    import traceback
    traceback.print_exc()
