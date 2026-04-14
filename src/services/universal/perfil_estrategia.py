from typing import Dict, Any, List

class PerfilEstrategiaPro:
    """Institutional Strategy Profiler. Defines the 'Doctrine' and 'Bias' of a setup."""
    def __init__(self, profile_id: str = "TREND_FOLLOWING_SWING"):
        self.profile_id = profile_id

    def get_profile_definition(self) -> Dict[str, Any]:
        return {
            "strategyProfileId": self.profile_id,
            "strategyHorizonClass": "SWING_TRADE",
            "signalStyleClass": "MOMENTUM_BREAKOUT",
            "riskStyleClass": "VOLATILITY_PARITY",
            "exitStyleClass": "SEMANTIC_EDGE_PRESERVATION",
            "runnerPreference": "HIGH_CONVICTION_ONLY",
            "protectionBias": "PROACTIVE_BREAKEVEN",
            "metricsPriorityPack": ["SHARPE", "MAX_DD", "STABILITY"],
            "validationBias": "CONSERVATIVE_WALK_FORWARD",
            "StrategyDoctrinePack": {
                "core_principle": "Preserve edge over mechanical stops",
                "regime_resilience": "Bull/Bear adapted",
                "max_drawdown_limit": 0.15
            }
        }
