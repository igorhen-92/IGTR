import h5py
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import os
import time

# IGTR - Institutional Market Data Seeder v2.0
# Objective: 81 Assets x 2 Years x D-1 (1H Timeframe)
# Target: hml/market_ticks_base_2Y_NEW.hdf5

H5_PATH = "hml/market_ticks_base_2Y_NEW.hdf5"
# Selection of 81 high-liquid assets (Deduplicated)
TICKERS_94 = sorted(list(set([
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

def run_seeder():
    print(f"🚀 [IGTR-SEED] Starting 81-Asset Seeder...")
    os.makedirs("hml", exist_ok=True)
    
    # yfinance limit for 1h is 730 days. We use 720 to be safe.
    end_date = datetime.now() - timedelta(days=1)
    start_date = end_date - timedelta(days=720) 
    
    # We use 1h for the 2Y base as per Blueprint Rule 12
    # Standard: [timestamp, open, high, low, close, volume]
    dt = np.dtype([
        ('timestamp', 'i8'),
        ('open', 'f4'),
        ('high', 'f4'),
        ('low', 'f4'),
        ('close', 'f4'),
        ('volume', 'f4')
    ])

    with h5py.File(H5_PATH, 'w') as f:
        count = 0
        for ticker in TICKERS_94[:81]:
            symbol = f"{ticker}.SA"
            print(f"📡 Fetching {symbol}...")
            
            try:
                df = yf.download(symbol, start=start_date, end=end_date, interval="1h", progress=False)
                
                if df.empty:
                    print(f"⚠️ [WARN] {symbol} returned no data.")
                    continue
                
                # Flatten MultiIndex if present
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)
                
                df = df.dropna()
                
                # Convert to structured array (Institutional Integrity Rule 12)
                data = np.zeros(len(df), dtype=dt)
                # Ensure we handle unix seconds (Institutional Standard)
                data['timestamp'] = df.index.view(np.int64)
                data['open'] = df['Open'].values
                data['high'] = df['High'].values
                data['low'] = df['Low'].values
                data['close'] = df['Close'].values
                data['volume'] = df['Volume'].values
                
                f.create_dataset(ticker, data=data, compression="gzip")
                count += 1
                print(f"✅ {ticker} Saved ({len(data)} candles).")
                
                # Throttling
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ [ERROR] Failed to seed {ticker}: {e}")

    print(f"\n🏆 [SEED COMPLETE] {count} assets persisted to {H5_PATH}.")

if __name__ == "__main__":
    run_seeder()
