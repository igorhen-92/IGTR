import random
import statistics
import math
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class RobustnessReport:
    pbo_score: float # Probability of Backtest Overfit (0 a 1)
    deflated_sharpe_ratio: float
    monte_carlo_var_95: float # Value at Risk baseado no percentile 5 das simulações de permutação
    monte_carlo_survival_rate: float # Frequência em que as trajetórias aleatórias terminam positivas (0 a 100)
    monte_carlo_p_value: float # Probabilidade da performance original ser aleatória
    is_institutional_safe: bool

class RobustezPro:
    """
    Laboratório Quântico de Engenharia do Caos e Mitigação de Overfitting.
    Exigência Institucional da Diretoria Quant para liberação no Promotion Gate.
    """
    def __init__(self, mc_simulations: int = 2000, risk_free_rate: float = 0.05):
        self.mc_simulations = mc_simulations
        self.risk_free_rate = risk_free_rate

    def render_dsr(self, sharpe_score: float, tested_variants: int) -> float:
        """
        Deflated Sharpe Ratio.
        Secreta a inflação artificial decorrente de tentar 500 setups num LLM para achar o melhor.
        Fórmula adaptada para ambiente V-Core: Penaliza suavemente via fator sqrt.
        """
        if tested_variants <= 1:
            return sharpe_score
            
        penalty_factor = math.sqrt(math.log(tested_variants)) * 0.15
        val = sharpe_score - penalty_factor
        return max(0.0, val)

    def execute_chaos_monkey_mc(self, trade_results_pct: List[float], initial_capital: float = 100.0) -> Dict[str, float]:
        """
        Gera milhares de realidades usando os mesmos exatos trades mas em ordem cronológica embaralhada.
        Se na realidade base ganhamos, mas em 70% dos embaralhamentos quebramos por Drawdown cruzado de Stop-Out... o setup é frágil.
        """
        if not trade_results_pct or len(trade_results_pct) < 10:
             return {"var_95": 0.0, "survival_rate": 0.0}
             
        final_equities = []
        survival_count = 0
        
        for _ in range(self.mc_simulations):
            shuffled = trade_results_pct[:]
            random.shuffle(shuffled)
            
            eq = initial_capital
            survived_streak = True
            for t in shuffled:
                eq = eq * (1 + t)
                if eq < (initial_capital * 0.5): # Drawdown > 50% é considerado Morte
                    survived_streak = False
                    break
                    
            final_equities.append(eq)
            if survived_streak and eq > initial_capital:
                survival_count += 1
                
        final_equities.sort()
        idx_95 = int(len(final_equities) * 0.05) # 5th percentile
        var_95 = (initial_capital - final_equities[idx_95]) / initial_capital
        survival_rate = (survival_count / self.mc_simulations) * 100.0
        
        # P-Value Calc: Quantas vezes o embaralhamento bateu o resultado original?
        original_eq = initial_capital
        for t in trade_results_pct: original_eq *= (1 + t)
        
        beaten_by_random = sum(1 for eq in final_equities if eq >= original_eq)
        p_value = beaten_by_random / self.mc_simulations
        
        return {"var_95": var_95, "survival_rate": survival_rate, "p_value": p_value}

    def compute_pbo_naive(self, is_metrics: float, oos_metrics: float) -> float:
        """
        Abstração simploria do PBO para demonstração: 
        Mede quão grave é o "In-Sample" maravilhoso contra o "Out-Of-Sample" pífio.
        """
        if is_metrics <= 0: return 0.0
        degradation = (is_metrics - oos_metrics) / is_metrics
        # Se degradou mais de 60%, a chance de ele ter ocorrido por puro overfit é de 85%+
        pbo = min(1.0, max(0.0, degradation * 1.5))
        return pbo

    def evaluate_setup_resilience(self, trades_pct: List[float], sharpe: float, trials: int, is_ret: float, oos_ret: float) -> RobustnessReport:
        """
        Emite o laudo final para o Gate de promoção Institucional.
        """
        mc_data = self.execute_chaos_monkey_mc(trades_pct)
        dsr = self.render_dsr(sharpe, trials)
        pbo = self.compute_pbo_naive(is_ret, oos_ret)
        
        # Hard limits da Diretoria
        is_safe = True
        if pbo > 0.40: is_safe = False
        if mc_data["survival_rate"] < 75.0: is_safe = False
        if mc_data["var_95"] > 0.30: is_safe = False # VaR95 > 30% = suicidio
        if dsr < 0.5: is_safe = False
        if mc_data["p_value"] >= 0.05: is_safe = False # P-Value >= 5% significa rejeição estatística

        return RobustnessReport(
            pbo_score=pbo,
            deflated_sharpe_ratio=dsr,
            monte_carlo_var_95=mc_data["var_95"],
            monte_carlo_survival_rate=mc_data["survival_rate"],
            monte_carlo_p_value=mc_data["p_value"],
            is_institutional_safe=is_safe
        )
