import logging
from typing import Dict, Any, List
import json
import math

logger = logging.getLogger(__name__)

class ResearchIntelligenceEngine:
    """Motor Econômico de Pesquisa (Dead Zones e Alpha Probability)"""

    @staticmethod
    def calculate_expected_research_roi(
        alpha_probability: float, 
        robustness_conversion_rate: float,
        computational_cost: float
    ) -> float:
        """
        Calcula o ROI esperado de pesquisar uma determinada região ou família.
        ROI = (Probabilidade * Taxa de Conversão Real) / Custo da API/Backtest
        """
        if computational_cost <= 0:
            return 0.0
        return (alpha_probability * robustness_conversion_rate) / computational_cost

    @staticmethod
    def evaluate_dead_zone_risk(proposed_parameters: Dict[str, Any], active_dead_zones: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Varre as Dead Zones ativas para verificar se a IA está tentando reexplorar
        um cemitério de parâmetros (Ex: RSI > 80).
        """
        if not active_dead_zones:
            return {"is_dead_zone": False, "matched_signature": None, "reason": None}

        # Simulação de Matcher de Região (Na prática, usaria ranges e operadores)
        # Aqui fazemos um match exato de chaves/valores presentes na toxic_parameters
        
        for dead_zone in active_dead_zones:
            toxic_params = dead_zone.get("toxic_parameters", {})
            signature = dead_zone.get("zone_signature", "UNKNOWN")
            reason = dead_zone.get("primary_failure_reason", "MULTIPLE_FAILURES")
            
            # Se a proposta contiver todos os parâmetros tóxicos com os mesmos valores, é bloqueado.
            # (Em produção, isso validaria ranges, ex: param_X in [10, 20])
            is_match = True
            for k, v in toxic_params.items():
                if proposed_parameters.get(k) != v:
                    is_match = False
                    break
                    
            if is_match and toxic_params: # Garante que não é um dict vazio
                return {
                    "is_dead_zone": True,
                    "matched_signature": signature,
                    "reason": reason
                }

        return {"is_dead_zone": False, "matched_signature": None, "reason": None}

    @staticmethod
    def scientific_leaderboard_scoring(
        is_sharpe: float,
        oos_sharpe: float,
        decay_ratio: float,
        effective_diversification: float,
        computational_cost: float
    ) -> float:
        """
        Ranqueamento Científico (O fim do Sharpe Isolado).
        A fórmula penaliza fortemente setups que desabam no OOS e que são caros de encontrar.
        """
        # Penaliza Sharpe se o Decay for violento
        temporal_robustness = min(is_sharpe, oos_sharpe) * max(0, decay_ratio)
        
        # Bônus por Diversificação (Alpha Independente)
        portfolio_contribution = temporal_robustness * (effective_diversification / 10.0) # Normalizando
        
        # Scientific Efficiency (Quanto Alpha por $ de custo)
        cost_penalty = 1.0 if computational_cost <= 0 else (1.0 / (1.0 + math.log10(max(1, computational_cost))))
        
        scientific_score = portfolio_contribution * cost_penalty
        
        return round(scientific_score, 4)
