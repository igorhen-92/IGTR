import pandas as pd
import sqlite3
import yfinance as yf
from datetime import datetime, timedelta
import os
import time

# IGTR - Institutional Market Data Seeder v3.0 (SQLite-Backed)
# Objective: 81 Assets x 2 Years x D-1 (1H Timeframe)
# Target: governance/market_data_institutional.db

import traceback

DB_PATH = "governance/market_data_v3.db"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH): os.remove(DB_PATH) # Start clean
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candles_1h (
            ticker TEXT,
            timestamp INTEGER,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL,
            PRIMARY KEY (ticker, timestamp)
        )
    """)
    conn.commit()
    conn.close()

def run_seeder():
    print(f"🚀 [IGTR-SEED-SQLITE] Starting Institutional Ingestion (Target: {DB_PATH})...")
    init_db()
    
    end_date = datetime.now() - timedelta(days=1)
    start_date = end_date - timedelta(days=720) 
    
    conn = sqlite3.connect(DB_PATH)
    
    count = 0
    for ticker_raw in TICKERS_81:
        ticker = ticker_raw.upper()
        symbol = f"{ticker}.SA"
        print(f"📡 Fetching {symbol}...")
        
        try:
            df = yf.download(symbol, start=start_date, end=end_date, interval="1h", progress=False)
            
            if df.empty:
                print(f"⚠️ [WARN] {symbol} returned no data.")
                continue
            
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            
            df = df.dropna()
            if df.empty: continue

            df_to_save = pd.DataFrame()
            df_to_save['ticker'] = [ticker] * len(df)
            df_to_save['timestamp'] = (df.index.astype('int64') // 10**9)
            
            # Use lowercase for to_sql mapping
            # Ensure we take the values to avoid MultiIndex issues
            df_to_save['open'] = df['Open'].astype(float).values
            df_to_save['high'] = df['High'].astype(float).values
            df_to_save['low'] = df['Low'].astype(float).values
            df_to_save['close'] = df['Close'].astype(float).values
            df_to_save['volume'] = df['Volume'].astype(float).values
            
            df_to_save.to_sql('candles_1h', conn, if_exists='append', index=False)
            
            count += 1
            print(f"✅ {ticker} Persisted ({len(df_to_save)} candles).")
            time.sleep(0.3)
            
        except Exception:
            print(f"❌ [ERROR] Failed to seed {ticker}:")
            traceback.print_exc()

    conn.close()
    print(f"\n🏆 [SEED COMPLETE] {count} assets indexed in {DB_PATH}.")

if __name__ == "__main__":
    run_seeder()
