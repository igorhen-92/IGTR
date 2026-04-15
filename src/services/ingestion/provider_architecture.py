from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import pandas as pd
import pytz

from src.models.market import Instrument
from src.models.market_data import MarketBar
from src.utils.time_utils import get_now_brt, BRT_TZ

class ProviderHealthRegistry:
    """Tracks provider availability and blocks failing ones to prevent cascading warnings."""
    def __init__(self):
        self._registry: Dict[str, dict] = {}
        
    def register_attempt(self, provider_name: str, symbol: str, success: bool, reason: str = ""):
        key = f"{provider_name}_{symbol}"
        if key not in self._registry:
            self._registry[key] = {"fails": 0, "last_fail_time": None, "blocked_until": None}
            
        if not success:
            self._registry[key]["fails"] += 1
            self._registry[key]["last_fail_time"] = get_now_brt()
            # If failed 2 times, block for 24h
            if self._registry[key]["fails"] >= 2:
                # Add 1 day
                self._registry[key]["blocked_until"] = get_now_brt().timestamp() + 86400 
        else:
            self._registry[key]["fails"] = 0
            self._registry[key]["blocked_until"] = None

    def is_blocked(self, provider_name: str, symbol: str) -> bool:
        key = f"{provider_name}_{symbol}"
        rec = self._registry.get(key)
        if not rec or not rec["blocked_until"]:
            return False
        
        # If block time hasn't passed, still blocked
        if get_now_brt().timestamp() < rec["blocked_until"]:
            return True
            
        # Unblock if time passed
        rec["blocked_until"] = None
        rec["fails"] = 0
        return False


class ProviderFailurePolicy:
    """Dictates what happens when a provider fails (skip, log silently, or raise)."""
    @staticmethod
    def handle_parsing_error(provider_name: str, symbol: str, error_msg: str) -> List[MarketBar]:
        # Log silently as diagnostic, but do not spray the terminal with errors.
        # This resolves the stooq tokenizing / HTTP limit error spam.
        # Can interop with IncidentManager if needed.
        return []
        
    @staticmethod
    def handle_zero_bars(provider_name: str, symbol: str) -> List[MarketBar]:
        return []


class ProviderResultNormalizer:
    """Ensures absolute institutional uniformity (Timezone BRT, Object conformity)."""
    @staticmethod
    def normalize_time(dt: datetime) -> datetime:
        # If naive, assume UTC 
        if dt.tzinfo is None:
            dt = pytz.utc.localize(dt)
        return dt.astimezone(BRT_TZ)

    @staticmethod
    def validate_integrity(o: float, h: float, l: float, c: float) -> bool:
        if h < (l - 0.0001) or h < (o - 0.0001) or h < (c - 0.0001) or l > (o + 0.0001) or l > (c + 0.0001):
            return False
        return True


class ProviderAdapter(ABC):
    """Refined Provider Interface (Architecture 3.0)."""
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
        """Fetches historical OHLCV data under resilience policies."""
        pass


class ProviderResolver:
    """Strategy that dynamically routes to the best available provider."""
    def __init__(self, providers: List[ProviderAdapter]):
        self.providers = providers
        self.health_registry = ProviderHealthRegistry()

    def resolve_fetching(
        self, 
        instrument: Instrument, 
        timeframe: str, 
        start: datetime, 
        end: datetime
    ) -> Tuple[List[MarketBar], Optional[str], bool]:
        
        for provider in self.providers:
            if self.health_registry.is_blocked(provider.source_name, instrument.ticker):
                continue
                
            try:
                bars = provider.fetch_historical_bars(instrument, timeframe, start, end)
                if bars:
                    self.health_registry.register_attempt(provider.source_name, instrument.ticker, True)
                    return bars, provider.source_name, False # bars, provider, is_fallback
                else:
                    self.health_registry.register_attempt(provider.source_name, instrument.ticker, False, "Zero Bars")
            except Exception as e:
                # Internal handled failure by policy
                self.health_registry.register_attempt(provider.source_name, instrument.ticker, False, str(e))
                ProviderFailurePolicy.handle_parsing_error(provider.source_name, instrument.ticker, str(e))
                continue
                
        return [], None, False
