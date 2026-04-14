import pandas as pd
import sqlite3
import yfinance as yf
from datetime import datetime, timedelta
import os
import time
import traceback
import numpy as np

# IGTR - Institutional Market Data Seeder v4.2 (Robust Batching)
# Objective: 81 Assets x 2 Years x D-1 (1H Timeframe)
# Target: governance/market_data_institutional_v1.db

DB_PATH = "governance/market_data_institutional_v1.db"

TICKERS_81 = sorted(list(set([
    'ABEV3', 'AZUL4', 'B3SA3', 'BBAS3', 'BBDC3', 'BBDC4', 'BBSE3', 'BPAC11', 
    'BRAP4', 'BRFS3', 'BRKM5', 'CCRO3', 'CEAB3', 'CMIG4', 'CPFE3', 'CPLE6', 
    'CSAN3', 'CSNA3', 'CYRE3', 'EGIE3', 'ELET3', 'ELET6', 'EMBR3', 'ENGI11', 
    'EQTL3', 'EZTC3', 'FLRY3', 'GGBR4', 'GOAU4', 'HAPV3', 'HYPE3', 'IGTI11', 
    'IRBR3', 'ITUB4', 'JBSS3', 'KLBN11', 'LREN3', 'MGLU3', 'MILS3', 'NTCO3', 
    'PETR3', 'PETR4', 'POMO4', 'PRIO3', 'RADL3', 'RAIL3', 'RDOR3', 'RENT3', 
    'RRRP3', 'SANB11', 'SBSP3', 'SUZB3', 'TIMS3', 'TOTS3', 'UGPA3', 'USIM5', 
    'VALE3', 'VAMO3', 'VBBR3', 'VIVT3', 'WEGE3', 'YDUQ3', 'ALOS3', 'ALPA4',
    'ASAI3', 'COGN3', 'SOMA3', 'TEND3', 'SIMH3', 'LOGG3', 'MYPK3', 'VLID3', 
    'FRAS3', 'KEPL3', 'UNIP6', 'AESB3', 'TAEE11', 'ROMI3', 'JHSF3', 'DIRR3'
])))

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH): 
        try: os.remove(DB_PATH)
        except: pass
    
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
    print(f"🚀 [IGTR-SEED-INST] Starting Institutional Ingestion (Target: {DB_PATH})...")
    init_db()
    
    # yfinance limit for 1h is ~730 days
    end_date = datetime.now() - timedelta(days=1)
    start_date = end_date - timedelta(days=720) 
    
    count = 0
    for ticker_raw in TICKERS_81:
        ticker = ticker_raw.upper()
        fetch_symbol = f"{ticker}.SA"
        print(f"📡 Fetching {ticker}...")
        
        try:
            df = yf.download(fetch_symbol, start=start_date, end=end_date, interval="1h", progress=False)
            
            if df.empty:
                print(f"⚠️ [WARN] {ticker} returned no data.")
                continue
            
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            
            df = df.dropna()
            if df.empty: continue

            # Robust Formatting for Institutional Database (SQLite-safe)
            df_to_save = pd.DataFrame()
            df_to_save['ticker'] = [ticker] * len(df)
            
            # Safe Unix timestamp conversion (Nanoseconds -> Seconds)
            # Using .values.view('int64') is the most direct way in modern numpy/pandas on Windows
            df_to_save['timestamp'] = (df.index.values.astype('datetime64[s]').astype(int))
            
            # Explicit float conversion
            df_to_save['open'] = df['Open'].astype(float).values
            df_to_save['high'] = df['High'].astype(float).values
            df_to_save['low'] = df['Low'].astype(float).values
            df_to_save['close'] = df['Close'].astype(float).values
            df_to_save['volume'] = df['Volume'].astype(float).values
            
            # Use separate connection per batch to avoid locks
            batch_conn = sqlite3.connect(DB_PATH)
            df_to_save.to_sql('candles_1h', batch_conn, if_exists='append', index=False)
            batch_conn.close()
            
            count += 1
            print(f"✅ {ticker} Persisted ({len(df_to_save)} candles).")
            time.sleep(0.4)
            
        except Exception:
            print(f"❌ [ERROR] Failed to seed {ticker}:")
            traceback.print_exc()

    print(f"\n🏆 [SEED COMPLETE] {count} assets indexed in {DB_PATH}.")

if __name__ == "__main__":
    run_seeder()
