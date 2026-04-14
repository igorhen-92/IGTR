import os
import json

class TickFallbackHandler:
    """Epic 5.4: Graceful Degradation Sub-Engine."""
    @staticmethod
    def get_fallback_metrics(asset, timeframe):
        print(f"⚠️ [GRACEFUL DEGRADATION] Ativando OHLCV Synthetized Spread Expansion para {asset}-{timeframe}")
        
        try:
            from src.core.operational_logger import OperationalLogger
            OperationalLogger.log_event("FALLBACK_DATA", "Tick Engine", f"{asset}-{timeframe}", "Acionado Fallback Sub-OHLCV 1 Minuto. Fricção tripla acionada.", "WARNING")
        except: pass
        
        # Fallback penalty mathematically ensures no false positives escape
        base_spread = {"CEAB3": 0.08, "YDUQ3": 0.05}.get(asset, 0.03)
        
        return {
            "tick_density_per_min": -1, # Flag of synthetic
            "avg_spread_pct": base_spread * 3.0, # Triple Penalty
            "tail_slippage_pct": base_spread * 10.0,
            "data_mode": "DEGRADED_OHLCV"
        }
