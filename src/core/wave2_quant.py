import logging
import math
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class QuantRobustnessEngine:
    """
    Motor de Robustez Quantitativa Institucional.
    Sortino, Calmar, CVaR, Ulcer Index, Distribution Stability.
    """

    @staticmethod
    def sortino_ratio(returns: List[float], risk_free_rate: float = 0.0) -> float:
        """Sortino = (mean - rf) / downside_deviation. Only penalizes negative vol."""
        if not returns or len(returns) < 2:
            return 0.0
        mean_r = sum(returns) / len(returns)
        downside = [min(0, r - risk_free_rate) ** 2 for r in returns]
        downside_dev = math.sqrt(sum(downside) / (len(downside) - 1))
        if downside_dev == 0:
            return 0.0
        return (mean_r - risk_free_rate) / downside_dev * math.sqrt(252)

    @staticmethod
    def calmar_ratio(returns: List[float]) -> float:
        """Calmar = Annualized Return / Max Drawdown."""
        if not returns or len(returns) < 2:
            return 0.0
        total_return = 1.0
        for r in returns:
            total_return *= (1 + r)
        annualized = total_return ** (252 / len(returns)) - 1
        
        # Max Drawdown
        peak = 1.0
        max_dd = 0.0
        equity = 1.0
        for r in returns:
            equity *= (1 + r)
            if equity > peak:
                peak = equity
            dd = (peak - equity) / peak
            if dd > max_dd:
                max_dd = dd
        
        if max_dd == 0:
            return 0.0
        return annualized / max_dd

    @staticmethod
    def cvar_95(returns: List[float]) -> float:
        """CVaR 95% (Expected Shortfall) — average loss beyond VaR."""
        if not returns or len(returns) < 20:
            return 0.0
        sorted_returns = sorted(returns)
        cutoff = max(1, int(len(sorted_returns) * 0.05))
        tail = sorted_returns[:cutoff]
        return sum(tail) / len(tail) if tail else 0.0

    @staticmethod
    def ulcer_index(returns: List[float]) -> float:
        """Ulcer Index — measures depth and duration of drawdowns."""
        if not returns or len(returns) < 2:
            return 0.0
        equity = 1.0
        peak = 1.0
        dd_squared_sum = 0.0
        
        for r in returns:
            equity *= (1 + r)
            if equity > peak:
                peak = equity
            dd_pct = ((peak - equity) / peak) * 100
            dd_squared_sum += dd_pct ** 2
        
        return math.sqrt(dd_squared_sum / len(returns))

    @staticmethod
    def max_drawdown(returns: List[float]) -> float:
        """Max Drawdown percentage."""
        if not returns:
            return 0.0
        peak = 1.0
        max_dd = 0.0
        equity = 1.0
        for r in returns:
            equity *= (1 + r)
            if equity > peak:
                peak = equity
            dd = (peak - equity) / peak
            if dd > max_dd:
                max_dd = dd
        return max_dd

    @staticmethod
    def distribution_stability_score(returns: List[float]) -> float:
        """Penalizes extreme skew and kurtosis (fat tails = unstable)."""
        if not returns or len(returns) < 4:
            return 0.0
        n = len(returns)
        mean = sum(returns) / n
        variance = sum((r - mean) ** 2 for r in returns) / (n - 1)
        std = math.sqrt(variance) if variance > 0 else 0.001
        
        # Skewness
        skew = sum((r - mean) ** 3 for r in returns) / (n * std ** 3)
        
        # Excess Kurtosis
        kurt = sum((r - mean) ** 4 for r in returns) / (n * std ** 4) - 3
        
        # Stability: penalize extreme skew (>|1|) and fat tails (kurt > 3)
        skew_penalty = max(0, 1.0 - abs(skew) / 2.0)
        kurt_penalty = max(0, 1.0 - max(0, kurt - 3) / 5.0)
        
        return round(skew_penalty * kurt_penalty, 4)

    @staticmethod
    def full_robustness_report(returns: List[float]) -> Dict[str, Any]:
        """Relatório completo de robustez quantitativa."""
        eng = QuantRobustnessEngine
        return {
            "sortino": round(eng.sortino_ratio(returns), 4),
            "calmar": round(eng.calmar_ratio(returns), 4),
            "cvar_95": round(eng.cvar_95(returns), 6),
            "ulcer_index": round(eng.ulcer_index(returns), 4),
            "max_drawdown": round(eng.max_drawdown(returns), 4),
            "distribution_stability": eng.distribution_stability_score(returns),
            "sample_size": len(returns)
        }
