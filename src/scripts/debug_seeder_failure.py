import pandas as pd
import sqlite3
import yfinance as yf
import traceback
import os

DB_PATH = "governance/debug_market.db"

def debug_ingestion():
    if os.path.exists(DB_PATH): os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    
    symbol = "ABEV3.SA"
    print(f"📡 Fetching {symbol} for debug...")
    
    try:
        df = yf.download(symbol, period="5d", interval="1h", progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
            
        df = df.dropna()
        df_to_save = pd.DataFrame()
        df_to_save['ticker'] = ["ABEV3"] * len(df)
        df_to_save['timestamp'] = (df.index.astype('int64') // 10**9)
        df_to_save['open'] = df['Open'].values
        df_to_save['high'] = df['High'].values
        df_to_save['low'] = df['Low'].values
        df_to_save['close'] = df['Close'].values
        df_to_save['volume'] = df['Volume'].values
        
        print("💾 Attempting to_sql...")
        df_to_save.to_sql('candles_1h', conn, if_exists='append', index=False)
        print("✅ Success!")
        
    except Exception:
        print("❌ FAILED!")
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    debug_ingestion()
