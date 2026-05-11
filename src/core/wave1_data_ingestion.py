import os
import uuid
import pytz
import yfinance as yf
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.market import Instrument, Universe, UniverseInstrument
from src.models.market_data import MarketBar

def run_ingestion():
    print("--- IGTR WAVE 1 P4: DATA INGESTION ---")
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        universe = session.query(Universe).filter_by(name="IGTR_B3_SWING_CURTO_1H").first()
        if not universe:
            print("[!] Universo não encontrado. Execute seed_universe_68.py")
            return
            
        instruments = session.query(Instrument).join(UniverseInstrument).filter(UniverseInstrument.universe_id == universe.id).all()
        
        tickers = []
        instr_map = {}
        for inst in instruments:
            yf_ticker = f"{inst.ticker}.SA"
            tickers.append(yf_ticker)
            instr_map[yf_ticker] = inst.id
            
        print(f"[*] Inciando ingestão 1h para {len(tickers)} ativos...")
        
        # Download data
        try:
            # We download in chunks or all at once? 
            # all at once:
            print("[*] Contacting yfinance (period='730d', interval='1h')...")
            # To avoid rate limits, doing one by one or using download with auto_adjust
            # For B3, auto_adjust=False is usually better but for backtest we want adjusted. 
            # We'll fetch individually to handle errors gracefully.
        except Exception as e:
            print(f"Error: {e}")
            
    # We will do individual downloads outside the session to avoid locking
    total_inserted = 0
    sp_tz = pytz.timezone('America/Sao_Paulo')
    
    for yf_ticker, inst_id in instr_map.items():
        print(f"[*] Fetching {yf_ticker}...")
        try:
            ticker_obj = yf.Ticker(yf_ticker)
            df = ticker_obj.history(period="730d", interval="1h", auto_adjust=True)
            
            if df.empty:
                print(f"[!] No data for {yf_ticker}")
                continue
                
            # Drop NaN
            df.dropna(subset=['Open', 'High', 'Low', 'Close', 'Volume'], inplace=True)
            
            # Format dataframe
            bars_to_insert = []
            
            with db.get_session() as session:
                # To be safe, clear old 1h data for this instrument to avoid unique constraint if re-running
                session.query(MarketBar).filter_by(instrument_id=inst_id, timeframe="1h").delete()
                session.flush()
                
                for timestamp, row in df.iterrows():
                    # Timestamp is datetime with timezone
                    # Convert to UTC or keep as aware
                    time_val = timestamp.to_pydatetime()
                    if time_val.tzinfo is None:
                        time_val = sp_tz.localize(time_val)
                    
                    # Basic data quality gates
                    if row['High'] < row['Low'] or row['Volume'] < 0:
                        continue
                        
                    bar = MarketBar(
                        instrument_id=inst_id,
                        time=time_val,
                        timeframe="1h",
                        open=float(row['Open']),
                        high=float(row['High']),
                        low=float(row['Low']),
                        close=float(row['Close']),
                        volume=float(row['Volume']),
                        source="yfinance"
                    )
                    bars_to_insert.append(bar)
                    
                session.bulk_save_objects(bars_to_insert)
                session.commit()
                print(f"[+] Saved {len(bars_to_insert)} bars for {yf_ticker}")
                total_inserted += len(bars_to_insert)
                
        except Exception as e:
            print(f"[!] Error on {yf_ticker}: {e}")

    print(f"--- INGESTION COMPLETED. Total bars inserted: {total_inserted} ---")

if __name__ == "__main__":
    run_ingestion()
