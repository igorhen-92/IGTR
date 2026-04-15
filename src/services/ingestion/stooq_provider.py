import os
import datetime
import pandas as pd
import requests
from io import StringIO
from typing import List, Optional

from src.models.market import Instrument
from src.models.market_data import MarketBar
from src.services.ingestion.provider_architecture import ProviderAdapter, ProviderResultNormalizer
from src.utils.logger import base_logger as logger
from src.utils.resilience import retry

class StooqProvider(ProviderAdapter):
    """
    Sovereign Stooq Provider (Rule 2, 8).
    High-resilience fallback for B3 historical data via CSV download.
    """

    @property
    def source_name(self) -> str:
        return "stooq"

    @retry(exceptions=(Exception,), tries=3, delay=5.0)
    def fetch_historical_bars(
        self,
        instrument: Instrument,
        timeframe: str,
        start: datetime.datetime,
        end: datetime.datetime
    ) -> List[MarketBar]:
        """
        Fetches historical data from Stooq (CSV).
        Stooq uses ticker.br for B3 stocks.
        """
        if timeframe != "1d":
            pass # Silent policy: Stooq simply cannot process anything except 1d right now

        # Stooq is case-sensitive for some B3 tickers; Use Uppercase (Rule 8)
        symbol = instrument.ticker.upper()
        if instrument.asset_class == "STOCKS":
            symbol = f"{symbol}.BR"

        url = f"https://stooq.com/q/d/l/?s={symbol}&i=d"

        # Browser-mimic headers to avoid 403 (Rule 8)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            if "Not Found" in response.text or "exceeded" in response.text.lower() or len(response.text) < 100:
                # Silently fail, ProviderHealthRegistry and Policy will handle blocking this provider or warning
                return []

            df = pd.read_csv(StringIO(response.text))
            if df.empty:
                return []

            # Clean & Filter by Date
            df['Date'] = pd.to_datetime(df['Date'])
            df = df[(df['Date'] >= start) & (df['Date'] <= end)]
            df = df.sort_values('Date')

            bars = []
            for _, row in df.iterrows():
                try:
                    # Stooq OHLCV Mapping
                    o, h, l, c = float(row['Open']), float(row['High']), float(row['Low']), float(row['Close'])
                    v = float(row['Volume'] or 0)

                    if not ProviderResultNormalizer.validate_integrity(o, h, l, c):
                        continue

                    bar = MarketBar(
                        instrument_id=instrument.id,
                        time=ProviderResultNormalizer.normalize_time(row['Date'].to_pydatetime()),
                        timeframe="1d",
                        open=o,
                        high=h,
                        low=l,
                        close=c,
                        volume=v,
                        source=self.source_name
                    )
                    bars.append(bar)
                except Exception:
                    continue

            return bars

        except Exception as e:
            # Caught by FailurePolicy
            raise
