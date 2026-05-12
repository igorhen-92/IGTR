import logging
from typing import List, Dict, Tuple
from datetime import datetime
import statistics
import math

logger = logging.getLogger(__name__)

class WalkForwardEngine:
    """Motor de Validação Temporal e Out-Of-Sample (V2: Rolling WFA)."""

    @staticmethod
    def calculate_sharpe(returns: List[float]) -> float:
        """Sharpe Ratio com sample stdev (N-1) — corrigido."""
        if not returns or len(returns) < 2:
            return 0.0
        avg = sum(returns) / len(returns)
        # Sample stdev (N-1) — correto para amostras finitas
        variance = sum((r - avg) ** 2 for r in returns) / (len(returns) - 1)
        stdev = variance ** 0.5
        if stdev == 0:
            return 0.0
        return avg / stdev * (252 ** 0.5)  # Anualizado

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
        """Calcula métricas IS e OOS (single window)."""
        is_sharpe = WalkForwardEngine.calculate_sharpe(in_sample_returns)
        oos_sharpe = WalkForwardEngine.calculate_sharpe(out_of_sample_returns)
        
        degradation_ratio = WalkForwardEngine.calculate_degradation(is_sharpe, oos_sharpe)
        classification = WalkForwardEngine.classify_decay(degradation_ratio, oos_sharpe)
        
        stability_score = min(1.0, max(0.0, degradation_ratio)) if classification != "COLLAPSED" else 0.0
        temporal_score = oos_sharpe * stability_score
        
        return {
            "in_sample_sharpe": round(is_sharpe, 4),
            "out_of_sample_sharpe": round(oos_sharpe, 4),
            "degradation_ratio": round(degradation_ratio, 4),
            "decay_classification": classification,
            "stability_score": round(stability_score, 4),
            "temporal_score": round(temporal_score, 4)
        }

    @staticmethod
    def rolling_walk_forward(
        returns: List[float],
        n_windows: int = 5,
        oos_pct: float = 0.20
    ) -> Dict:
        """
        Rolling Walk-Forward Analysis — múltiplas janelas overlapping.
        Cada janela: 80% IS, 20% OOS (configurável).
        Retorna robustez agregada de todas as janelas.
        """
        if not returns or len(returns) < 30:
            return {
                "n_windows": 0,
                "windows": [],
                "avg_degradation": 0.0,
                "worst_degradation": 0.0,
                "consistency_score": 0.0,
                "rolling_classification": "INSUFFICIENT_DATA"
            }
        
        total = len(returns)
        window_size = total // n_windows
        
        # Ensure minimum window size
        if window_size < 10:
            n_windows = max(2, total // 10)
            window_size = total // n_windows
        
        oos_size = max(3, int(window_size * oos_pct))
        is_size = window_size - oos_size
        
        windows = []
        degradations = []
        oos_sharpes = []
        
        for i in range(n_windows):
            start = i * window_size
            is_end = start + is_size
            oos_end = min(start + window_size, total)
            
            if oos_end > total:
                break
                
            is_returns = returns[start:is_end]
            oos_returns = returns[is_end:oos_end]
            
            if len(is_returns) < 5 or len(oos_returns) < 3:
                continue
            
            result = WalkForwardEngine.evaluate_temporal_robustness(is_returns, oos_returns)
            result["window_index"] = i
            result["is_start"] = start
            result["oos_end"] = oos_end
            windows.append(result)
            degradations.append(result["degradation_ratio"])
            oos_sharpes.append(result["out_of_sample_sharpe"])
        
        if not windows:
            return {
                "n_windows": 0, "windows": [], "avg_degradation": 0.0,
                "worst_degradation": 0.0, "consistency_score": 0.0,
                "rolling_classification": "INSUFFICIENT_DATA"
            }
        
        avg_deg = sum(degradations) / len(degradations)
        worst_deg = min(degradations)
        
        # Consistency: how many windows are STABLE?
        stable_count = sum(1 for w in windows if w["decay_classification"] == "STABLE")
        consistency = stable_count / len(windows)
        
        # Overall classification
        if consistency >= 0.8:
            rolling_class = "ROBUST"
        elif consistency >= 0.5:
            rolling_class = "ACCEPTABLE"
        elif consistency >= 0.3:
            rolling_class = "FRAGILE"
        else:
            rolling_class = "UNSTABLE"
        
        return {
            "n_windows": len(windows),
            "windows": windows,
            "avg_degradation": round(avg_deg, 4),
            "worst_degradation": round(worst_deg, 4),
            "consistency_score": round(consistency, 4),
            "rolling_classification": rolling_class,
            "avg_oos_sharpe": round(sum(oos_sharpes) / len(oos_sharpes), 4) if oos_sharpes else 0.0
        }
