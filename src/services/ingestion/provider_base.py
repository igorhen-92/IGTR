from abc import ABC, abstractmethod
from datetime import datetime
from typing import List

from src.models.market import Instrument
from src.models.market_data import MarketBar


class MarketDataProvider(ABC):
    """
    Abstract interface for all Market Data ingestion providers.
    Shields the application from vendor-specific logic (e.g. YFinance vs Bloomberg).
    """

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Name of the data source."""
        pass

    @abstractmethod
    def fetch_historical_bars(
        self,
        instrument: Instrument,
        timeframe: str,
        start: datetime,
        end: datetime
    ) -> List[MarketBar]:
        """
        Fetches historical OHLCV data.
        Returns unpersisted MarketBar objects.
        """
        pass
