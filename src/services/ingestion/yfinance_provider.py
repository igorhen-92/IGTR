from datetime import datetime
from typing import List, Optional

import pandas as pd
import yfinance as yf

from src.models.market import Instrument
from src.models.market_data import MarketBar
from src.services.ingestion.provider_base import MarketDataProvider
from src.utils.logger import base_logger as logger
from src.utils.resilience import retry


class YFinanceProvider(MarketDataProvider):
    """
    Refined implementation of MarketDataProvider using Yahoo Finance.
    Adheres to Institutional Rule 2 & 6.
    """

    @property
    def source_name(self) -> str:
        return "yfinance"

    @retry(exceptions=(Exception,), tries=3, delay=2.0, backoff=2.0)
    def fetch_historical_bars(
        self,
        instrument: Instrument,
        timeframe: str,
        start: datetime,
        end: datetime
    ) -> List[MarketBar]:
        """
        Fetches historical data using yfinance. 
        Enforces Rule 4 (D-1) by validating end date in the caller,/
        but also performs local safety checks.
        """
        logger.info(f"[{self.source_name}] Requesting {instrument.ticker} ({timeframe}) window: {start.date()} to {end.date()}")

        # Rule 2: Institutional Ticker Identity (5 characters)
        # Any .SA suffix is handled strictly internally
        clean_ticker = instrument.ticker.replace(".SA", "").strip().upper()
        symbol = f"{clean_ticker}.SA" if instrument.asset_class == "STOCKS" else clean_ticker

        try:
            # Rule 10: Robust Multi-provider Normalization
            df = yf.download(
                symbol, 
                start=start, 
                end=end, 
                interval=timeframe, 
                progress=False,
                auto_adjust=True
            )
            
            if df.empty:
                logger.warning(f"[{self.source_name}] Zero bars returned for {symbol}.")
                return []

            # Clean Data (Rule 10): Handle MultiIndex columns (yf 0.2.40+)
            # If the ticker is the top level index, flatten it to get Open, High, Low, Close, Volume
            if isinstance(df.columns, pd.MultiIndex):
                logger.debug(f"[{self.source_name}] MultiIndex detected for {symbol}. Selecting price level...")
                # Usually (Price, Ticker). We want Price (Level 0) or Ticker (Level 1)?
                # Standard yf returns (Price, Ticker). Let's drop Ticker level.
                df.columns = df.columns.get_level_values(0)

            # Ensure unique columns (sometimes yf returns duplicates in specific windows)
            df = df.loc[:, ~df.columns.duplicated()]
            
            # Map standard columns to canonical names
            col_map = {
                'Open': 'Open', 'High': 'High', 'Low': 'Low', 'Close': 'Close', 'Volume': 'Volume',
                'Adj Close': 'Close'
            }
            df = df.rename(columns=col_map)
            df = df.dropna(subset=['Open', 'High', 'Low', 'Close'])

            bars = []
            for timestamp, row in df.iterrows():
                try:
                    # Robust mapping (Rule 6)
                    o = float(row['Open'])
                    h = float(row['High'])
                    l = float(row['Low'])
                    c = float(row['Close'])
                    v = float(row['Volume'] or 0)

                    # Rule 10: Structural Integrity Check
                    if h < (l - 0.0001) or h < (o - 0.0001) or h < (c - 0.0001) or l > (o + 0.0001) or l > (c + 0.0001):
                        continue

                    bar = MarketBar(
                        instrument_id=instrument.id,
                        time=pd.to_datetime(timestamp).to_pydatetime(),
                        timeframe=timeframe,
                        open=o,
                        high=h,
                        low=l,
                        close=c,
                        volume=v,
                        source=self.source_name
                    )
                    bars.append(bar)
                except Exception as e:
                    logger.debug(f"[{self.source_name}] Row normalization error for {symbol}: {e}")
                    continue

            logger.info(f"[{self.source_name}] Delivered {len(bars)} canonical bars for {instrument.ticker}.")
            return bars

        except Exception as e:
            logger.error(f"[{self.source_name}] Critical failure fetching {symbol}: {e}")
            raise
