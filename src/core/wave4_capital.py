import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class CapitalGovernanceEngine:
    """
    Motor de Governança de Capital.
    Divide capital em buckets, controla heat, bloqueia overexposure.
    """
    
    HEAT_BREAKER_THRESHOLD = 0.60  # 60% — congela novas entradas
    MAX_SINGLE_TRADE_PCT = 0.05     # 5% do capital total por trade individual
    
    @staticmethod
    def calculate_heat(current_exposure: float, total_capital: float) -> float:
        """Portfolio Heat = Exposição Ativa / Capital Total."""
        if total_capital <= 0:
            return 1.0
        return current_exposure / total_capital

    @staticmethod
    def check_allocation(
        trade_value: float,
        bucket_exposure: float,
        bucket_limit: float,
        total_capital: float,
        total_exposure: float
    ) -> Dict[str, Any]:
        """
        Verifica se uma nova alocação é permitida.
        Retorna veredicto e detalhes.
        """
        # 1. Single trade size check
        trade_pct = trade_value / total_capital if total_capital > 0 else 1.0
        single_trade_ok = trade_pct <= CapitalGovernanceEngine.MAX_SINGLE_TRADE_PCT
        
        # 2. Bucket exposure check
        new_bucket_exposure = bucket_exposure + trade_value
        bucket_ok = new_bucket_exposure <= bucket_limit
        
        # 3. Portfolio heat check
        new_total_exposure = total_exposure + trade_value
        new_heat = CapitalGovernanceEngine.calculate_heat(new_total_exposure, total_capital)
        heat_ok = new_heat <= CapitalGovernanceEngine.HEAT_BREAKER_THRESHOLD
        
        # Veredicto
        all_ok = single_trade_ok and bucket_ok and heat_ok
        verdict = "APPROVED" if all_ok else "REJECTED"
        
        reason = None
        breaker = None
        if not single_trade_ok:
            reason = f"SINGLE_TRADE: {trade_pct:.2%} > {CapitalGovernanceEngine.MAX_SINGLE_TRADE_PCT:.2%}"
            breaker = "OVEREXPOSURE_BREAKER"
        elif not bucket_ok:
            reason = f"BUCKET_LIMIT: {new_bucket_exposure:.0f} > {bucket_limit:.0f}"
            breaker = "CAPITAL_BREAKER"
        elif not heat_ok:
            reason = f"HEAT: {new_heat:.2%} > {CapitalGovernanceEngine.HEAT_BREAKER_THRESHOLD:.2%}"
            breaker = "HEAT_BREAKER"
        
        return {
            "verdict": verdict,
            "reason": reason,
            "breaker": breaker,
            "trade_pct": round(trade_pct, 4),
            "new_heat": round(new_heat, 4),
            "new_bucket_exposure": round(new_bucket_exposure, 2)
        }
