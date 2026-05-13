import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    print("--- FASE 5: PROMOTED SETUP ---")
    setup = conn.execute(text("SELECT * FROM igtr.setup_versions WHERE version_id = 'v1.2.3-ITUB4'")).mappings().fetchone()
    if setup:
        print(f"Status: {setup.get('status')}")
        print(f"Parameters: {setup.get('parameters_jsonb')}")
        print(f"Owner: {setup.get('owner_id')}")
        print(f"Instance ID: {setup.get('instance_id')}")
    else:
        print("Setup v1.2.3-ITUB4 NOT FOUND in setup_versions.")

    print("\n--- FASE 4: METRIC MATRIX TRADES ---")
    trades = conn.execute(text("SELECT COUNT(*) as count FROM igtr.setup_trades WHERE version_id = 'v1.2.3-ITUB4'")).mappings().fetchone()
    print(f"Number of trades: {trades['count']}")
    
    if trades['count'] > 0:
        first_trade = conn.execute(text("SELECT * FROM igtr.setup_trades WHERE version_id = 'v1.2.3-ITUB4' LIMIT 1")).mappings().fetchone()
        print(f"Sample trade product_id: {first_trade.get('product_id')}")
        print(f"Sample trade net_pnl: {first_trade.get('net_pnl')}")
        print(f"Sample trade gross_pnl: {first_trade.get('gross_pnl')}")
    
    print("\n--- FASE 4: METRIC SNAPSHOTS ---")
    try:
        snapshots = conn.execute(text("SELECT COUNT(*) as count FROM igtr.metric_snapshots WHERE setup_version_id = 'v1.2.3-ITUB4'")).mappings().fetchone()
        print(f"Number of metric snapshots: {snapshots['count']}")
    except Exception as e:
        print(f"Error querying metric_snapshots: {e}")

