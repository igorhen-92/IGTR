from typing import Dict, Any, List

class SeedSetupPro:
    """
    IGTR Universal Library: SeedSetupPro.
    Role: Definition of the First Operational Domain.
    Domain: Swing Trade B3 Ações (2-5 days).
    Logic: Momentum & Pullback.
    """

    def __init__(self):
        self.code = "IGTR_SWING_CORE"
        self.version = "v0.0.1"
        self.horizon = "2-3_DAYS" # Unified with Board mandate
        self.logic = "MOMENTUM_PULLBACK_REGIME"
        self.asset_universe = ["PETR4", "VALE3", "ITUB4", "BBDC4", "ABEV3"]

    def get_seed_definition(self) -> Dict[str, Any]:
        """
        Official IGTR_SWING_CORE Specification (Master Blueprint 4.13).
        """
        return {
            "setup_code": self.code,
            "version": self.version,
            "horizon": self.horizon,
            "logic": self.logic,
            "asset_universe": self.asset_universe,
            "entry_criteria": {
                "radar": "SMA_CROSS_MOMENTUM",
                "pullback_max": 0.02, # 2% max from EMA
                "regime_filter": "NORMAL_VOLATILITY",
                "alignment": "M15_H1_TREND_ALIGNMENT"
            },
            "exit_criteria": {
                "tp_partial": 0.02, # 2% (1R approx)
                "tp_final_trail": "ATR_TRAILING",
                "sl_initial": 0.02, # 2%
                "context_decay_exit": True # Exit if quality drops below threshold
            },
            "risk_management": {
                "sizing_mode": "RISK_UNIT_FIXED",
                "risk_per_trade_pct": 0.005, # 0.5% of total capital
                "max_exposure": 0.4 # 40% aggregate
            },
            "filters": {
                "min_liquidity": 15000000, # 15M BRL/day (Hardened)
                "max_spread": 0.004
            }
        }
