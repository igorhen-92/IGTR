import pandas as pd
import sqlite3
import yfinance as yf
from datetime import datetime, timedelta
import traceback

DB_PATH = "governance/debug_v4.db"

def debug_v4():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS candles_1h")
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
    
    ticker = "ABEV3"
    fetch_symbol = f"{ticker}.SA"
    print(f"📡 Fetching {ticker}...")
    
    try:
        df = yf.download(fetch_symbol, period="5d", interval="1h", progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        df = df.dropna()
        df_to_save = pd.DataFrame()
        df_to_save['ticker'] = [ticker] * len(df)
        df_to_save['timestamp'] = (df.index.astype('int64') // 10**9)
        
        df_to_save['open'] = df['Open'].astype(float).values
        df_to_save['high'] = df['High'].astype(float).values
        df_to_save['low'] = df['Low'].astype(float).values
        df_to_save['close'] = df['Close'].astype(float).values
        df_to_save['volume'] = df['Volume'].astype(float).values
        
        print("📊 DTYPES:")
        print(df_to_save.dtypes)
        print("📊 SAMPLE:")
        print(df_to_save.head(1))
        
        df_to_save.to_sql('candles_1h', conn, if_exists='append', index=False)
        print("✅ Success!")
        
    except Exception:
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    debug_v4()
