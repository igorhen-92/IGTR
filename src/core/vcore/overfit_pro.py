import math
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class OverfitEvidencePack:
    pbo_score: float
    dsr_score: float
    oos_degradation: float
    edge_concentration: float
    generalization_score: float
    complexity_penalty: float

class OverfitPro:
    """
    Laboratório Especializado em Detecção de Data Mining.
    Isola PBO, DSR e Degradação OOS de testes estatísticos brutos de stress.
    """
    def __init__(self, trials_penalty_factor: float = 0.15):
        self.trials_penalty_factor = trials_penalty_factor

    def apply_dsr(self, sharpe_score: float, tested_variants: int) -> float:
        """Deflaciona o Sharpe descontando as múltiplas tentativas da IA"""
        if tested_variants <= 1: return sharpe_score
        penalty = math.sqrt(math.log(tested_variants)) * self.trials_penalty_factor
        return max(0.0, sharpe_score - penalty)

    def measure_edge_concentration(self, pnl_array: List[float]) -> float:
        """Mede se o lucro depende de poucas distorções (Outliers)."""
        if not pnl_array: return 1.0
        total_pnl = sum([p for p in pnl_array if p > 0])
        if total_pnl <= 0: return 1.0
        
        sorted_pnl = sorted([p for p in pnl_array if p > 0], reverse=True)
        top_2_pct = sum(sorted_pnl[:max(1, int(len(sorted_pnl)*0.05))]) / total_pnl
        return min(1.0, top_2_pct) # 1.0 = Todo lucro veio do top 5% dos trades (Crime)

    def pack_overfit_evidence(self, is_ret: float, oos_ret: float, sharpe: float, variants: int, pnl_array: List[float], nb_rules: int) -> OverfitEvidencePack:
        degradation_ratio = (is_ret - oos_ret) / is_ret if is_ret > 0 else 1.0
        pbo = min(1.0, max(0.0, degradation_ratio * 1.5))
        concentration = self.measure_edge_concentration(pnl_array)
        complexity_penalty = (nb_rules / 20.0) # Penaliza modelos com muitas regras 
        
        dsr = self.apply_dsr(sharpe, variants)
        generalization = max(0.0, 1.0 - (pbo + concentration + complexity_penalty)/3)

        return OverfitEvidencePack(pbo, dsr, degradation_ratio, concentration, generalization, complexity_penalty)
