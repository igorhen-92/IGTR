import os
import json
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
with db.engine.connect() as conn:
    print("--- ULTIMOS SINAIS B3SA3 ---")
    res = conn.execute(text("SELECT timestamp, asset, setup_id, entry_price, target_price, stop_price FROM ops.signals_v3_5 WHERE asset = 'B3SA3' ORDER BY timestamp DESC LIMIT 5")).fetchall()
    for row in res:
        print(dict(zip(['timestamp', 'asset', 'setup_id', 'entry_price', 'target_price', 'stop_price'], row)))

    print("\n--- ULTIMOS MARKET BARS B3SA3 ---")
    res = conn.execute(text("SELECT m.time, i.ticker, m.close FROM market.market_bars m JOIN market.instruments i ON m.instrument_id = i.id WHERE i.ticker = 'B3SA3' ORDER BY m.time DESC LIMIT 5")).fetchall()
    for row in res:
        print(dict(zip(['time', 'ticker', 'close'], row)))
