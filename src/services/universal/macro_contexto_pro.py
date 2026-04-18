from typing import Dict, Any
from src.core.contracts_v2 import MacroContextoProOutput, SystemMetadata

class MacroContextoPro:
    """
    IGTR Universal Library: MacroContextoPro.
    Role: Environmental Market Analysis.
    Faz: Regime detection, Volatility classification, Trend alignment.
    Nao Faz: Entry signals, Position management.
    """

    def __init__(self, metadata: SystemMetadata):
        self.metadata = metadata

    def execute(self, market_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determines the institutional market regime.
        """
        vol = market_metrics.get("volatility", 0.0)
        ma_fast = market_metrics.get("ma_20", 100)
        ma_slow = market_metrics.get("ma_200", 95)
        
        regime = "SIDEWAYS"
        if ma_fast > ma_slow * 1.02:
            regime = "BULL" if vol < 0.02 else "BULL_VOLATILE"
        elif ma_fast < ma_slow * 0.98:
            regime = "BEAR"
            
        output = {
            "metadata": self.metadata,
            "macroRiskState": regime,
            "commodityState": "STABLE", # Default for now
            "indexState": "STABLE",
            "dollarState": "STABLE",
            "ratesState": "STABLE",
            "macroAlignment": 1.0 if regime == "BULL" else 0.5 if regime == "SIDEWAYS" else 0.0,
            "correlationSupport": 0.8 # Placeholder
        }
        
        return MacroContextoProOutput(**output).model_dump()
