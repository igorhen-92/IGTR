import os
import logging
import pandas as pd
import yfinance as yf
from datetime import datetime

logger = logging.getLogger(__name__)

CACHE_DIR = os.path.join(os.path.dirname(__file__), ".cache")
os.makedirs(CACHE_DIR, exist_ok=True)

def fetch_b3_data(ticker: str, start_date: str = "2020-01-01", end_date: str = None, use_cache: bool = True) -> pd.DataFrame:
    """
    Busca dados reais da B3 pelo Yahoo Finance.
    Converte nomes de ativos para o sufixo '.SA'.
    Sanitiza NaNs e salva no cache em formato parquet para acelerar loop de evolucao.
    """
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
        
    safe_ticker = ticker if ticker.endswith(".SA") else f"{ticker}.SA"
    cache_file = os.path.join(CACHE_DIR, f"{safe_ticker}_{start_date}_{end_date}.parquet")
    
    if use_cache and os.path.exists(cache_file):
        logger.info(f"Loading cached data for {safe_ticker}")
        return pd.read_parquet(cache_file)
        
    logger.info(f"Fetching real market data for {safe_ticker} from {start_date} to {end_date}")
    
    try:
        df = yf.download(safe_ticker, start=start_date, end=end_date, progress=False)
        
        # Flatten columns if multi-index (yfinance behavior)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
            
        # Padroniza para lower case, requisito do strategy_pipeline
        df.columns = [c.lower() for c in df.columns]
        
        # Sanitizacao
        df = df.dropna(subset=['close'])
        df['open'] = df['open'].fillna(df['close'])
        df['high'] = df['high'].fillna(df['close'])
        df['low'] = df['low'].fillna(df['close'])
        df['volume'] = df['volume'].fillna(0)
        
        if use_cache and not df.empty:
            df.to_parquet(cache_file)
            
        return df
        
    except Exception as e:
        logger.error(f"Failed to fetch market data for {safe_ticker}: {e}")
        return pd.DataFrame()
