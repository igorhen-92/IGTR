from typing import Dict, Any

class MacroContextoPro:
    """
    IGTR Universal Library: MacroContextoPro.
    Role: Environmental Market Analysis.
    Faz: Regime detection, Volatility classification, Trend alignment.
    Nao Faz: Entry signals, Position management.
    """

    @staticmethod
    def analyze_environment(market_metrics: Dict[str, Any]) -> Dict[str, Any]:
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
            
        return {
            "marketRegime": regime,
            "volatilityClass": "HIGH" if vol > 0.03 else "LOW",
            "macroAlignment": 1.0 if regime == "BULL" else 0.5 if regime == "SIDEWAYS" else 0.0,
            "contextPack": {
                "trend_slope": round(ma_fast / ma_slow - 1, 4),
                "is_institutional_ready": vol > 0.005
            }
        }
