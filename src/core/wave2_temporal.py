import logging
from typing import List, Dict, Tuple
from datetime import datetime
import statistics

logger = logging.getLogger(__name__)

class WalkForwardEngine:
    """Motor de Validação Temporal e Out-Of-Sample."""

    @staticmethod
    def calculate_sharpe(returns: List[float]) -> float:
        if not returns or len(returns) < 2:
            return 0.0
        avg = sum(returns) / len(returns)
        variance = sum((r - avg) ** 2 for r in returns) / len(returns)
        stdev = variance ** 0.5
        if stdev == 0:
            return 0.0
        return avg / stdev * (252 ** 0.5) # Anualizado simplificado

    @staticmethod
    def calculate_degradation(is_sharpe: float, oos_sharpe: float) -> float:
        """Mede a degradação entre treino e teste. 1.0 = igual. < 1.0 = piorou."""
        if is_sharpe <= 0:
            return 0.0
        return oos_sharpe / is_sharpe

    @staticmethod
    def classify_decay(degradation_ratio: float, oos_sharpe: float) -> str:
        if oos_sharpe < 0:
            return "COLLAPSED"
        if degradation_ratio >= 0.8:
            return "STABLE"
        if degradation_ratio >= 0.4:
            return "DECAYING"
        return "FRAGILE"

    @staticmethod
    def evaluate_temporal_robustness(
        in_sample_returns: List[float], 
        out_of_sample_returns: List[float]
    ) -> Dict:
        """
        Calcula as métricas IS e OOS, retornando o pacote de Temporal Validation.
        """
        is_sharpe = WalkForwardEngine.calculate_sharpe(in_sample_returns)
        oos_sharpe = WalkForwardEngine.calculate_sharpe(out_of_sample_returns)
        
        degradation_ratio = WalkForwardEngine.calculate_degradation(is_sharpe, oos_sharpe)
        classification = WalkForwardEngine.classify_decay(degradation_ratio, oos_sharpe)
        
        stability_score = min(1.0, max(0.0, degradation_ratio)) if classification != "COLLAPSED" else 0.0
        
        # Temporal Score é o Sharpe OOS penalizado pela degradação
        temporal_score = oos_sharpe * stability_score
        
        return {
            "in_sample_sharpe": round(is_sharpe, 4),
            "out_of_sample_sharpe": round(oos_sharpe, 4),
            "degradation_ratio": round(degradation_ratio, 4),
            "decay_classification": classification,
            "stability_score": round(stability_score, 4),
            "temporal_score": round(temporal_score, 4)
        }
