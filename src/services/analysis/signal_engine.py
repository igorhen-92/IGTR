from typing import List, Dict, Any
from datetime import datetime
from src.models.market_data import MarketBar
from src.utils.logger import base_logger as logger

class SignalEngine:
    """
    Deterministic engine to generate explainable signals from market data.
    """
    
    @staticmethod
    def calculate_trend(bars: List[MarketBar], period: int = 20) -> Dict[str, Any]:
        """Trend Signal: Is the current price above the SMA?"""
        if len(bars) < period:
            return {"name": "Trend", "value": 0.0, "met": False, "explanation": f"Insufficient data ({len(bars)}/{period})"}
        
        closes = [b.close for b in bars[-period:]]
        sma = sum(closes) / period
        current_price = bars[-1].close
        met = current_price > sma
        
        return {
            "name": "Trend",
            "value": 1.0 if met else 0.0,
            "met": met,
            "explanation": f"Price ({current_price:.2f}) {'above' if met else 'below'} SMA{period} ({sma:.2f})"
        }

    @staticmethod
    def calculate_momentum(bars: List[MarketBar], period: int = 10) -> Dict[str, Any]:
        """Momentum Signal: Rate of Change (ROC) over N periods."""
        if len(bars) < period + 1:
            return {"name": "Momentum", "value": 0.0, "met": False, "explanation": "Insufficient data"}
        
        current_price = bars[-1].close
        past_price = bars[-(period + 1)].close
        roc = (current_price - past_price) / past_price if past_price != 0 else 0
        met = roc > 0
        
        return {
            "name": "Momentum",
            "value": 1.0 if met else 0.0,
            "met": met,
            "explanation": f"ROC{period} is {roc*100:.2f}% ({'positive' if met else 'negative'})"
        }

    @staticmethod
    def calculate_breakout(bars: List[MarketBar], period: int = 20) -> Dict[str, Any]:
        """Breakout Signal: Is price at a 20-period high?"""
        if len(bars) < period + 1:
            return {"name": "Breakout", "value": 0.0, "met": False, "explanation": "Insufficient data"}
        
        current_price = bars[-1].close
        lookback_bars = bars[-(period + 1):-1]
        highest_high = max([b.high for b in lookback_bars])
        met = current_price > highest_high
        
        return {
            "name": "Breakout",
            "value": 1.0 if met else 0.0,
            "met": met,
            "explanation": f"Price ({current_price:.2f}) {'broke' if met else 'did not break'} high ({highest_high:.2f})"
        }
