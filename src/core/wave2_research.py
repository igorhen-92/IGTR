import logging
from typing import Dict, Any, List
import json
import math

logger = logging.getLogger(__name__)

class ResearchIntelligenceEngine:
    """Motor Econômico de Pesquisa (Dead Zones V2 com Proximity e Alpha Probability)"""

    @staticmethod
    def calculate_expected_research_roi(
        alpha_probability: float, 
        robustness_conversion_rate: float,
        computational_cost: float
    ) -> float:
        """ROI = (Probabilidade * Taxa de Conversão Real) / Custo da API/Backtest"""
        if computational_cost <= 0:
            return 0.0
        return (alpha_probability * robustness_conversion_rate) / computational_cost

    @staticmethod
    def _normalize_param(value: float, min_val: float, max_val: float) -> float:
        """Normaliza parâmetro para [0, 1]."""
        if max_val == min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    @staticmethod
    def _calculate_parameter_distance(proposed: Dict[str, Any], toxic_center: Dict[str, Any], 
                                       param_ranges: Dict[str, tuple] = None) -> float:
        """
        Calcula distância Euclidiana normalizada entre proposta e centro tóxico.
        Apenas parâmetros numéricos compartilhados são considerados.
        """
        shared_keys = set(proposed.keys()) & set(toxic_center.keys())
        numeric_keys = []
        
        for k in shared_keys:
            try:
                float(proposed[k])
                float(toxic_center[k])
                numeric_keys.append(k)
            except (ValueError, TypeError):
                # String params: exact match contribui distância 0 ou 1
                if proposed.get(k) == toxic_center.get(k):
                    pass  # Same value = closer
                    
        if not numeric_keys:
            return float('inf')  # No comparable params
        
        squared_sum = 0.0
        for k in numeric_keys:
            p_val = float(proposed[k])
            t_val = float(toxic_center[k])
            
            # Normalize if ranges provided
            if param_ranges and k in param_ranges:
                min_v, max_v = param_ranges[k]
                p_norm = ResearchIntelligenceEngine._normalize_param(p_val, min_v, max_v)
                t_norm = ResearchIntelligenceEngine._normalize_param(t_val, min_v, max_v)
            else:
                # Auto-normalize: use toxic value as scale
                scale = abs(t_val) if t_val != 0 else 1.0
                p_norm = p_val / scale
                t_norm = 1.0  # toxic center is always 1.0 in its own scale
            
            squared_sum += (p_norm - t_norm) ** 2
        
        return math.sqrt(squared_sum / len(numeric_keys))

    @staticmethod
    def evaluate_dead_zone_risk(proposed_parameters: Dict[str, Any], 
                                 active_dead_zones: List[Dict[str, Any]],
                                 default_radius: float = 0.15) -> Dict[str, Any]:
        """
        Dead Zone V2: Proximity-based matching.
        Bloqueia se a proposta estiver dentro do raio de qualquer dead zone.
        Impede escape por variações mínimas de parâmetros.
        """
        if not active_dead_zones:
            return {"is_dead_zone": False, "matched_signature": None, "reason": None, "distance": None}

        closest_distance = float('inf')
        closest_zone = None
        
        for dead_zone in active_dead_zones:
            toxic_params = dead_zone.get("toxic_parameters", {})
            signature = dead_zone.get("zone_signature", "UNKNOWN")
            reason = dead_zone.get("primary_failure_reason", "MULTIPLE_FAILURES")
            radius = dead_zone.get("dead_zone_radius", default_radius)
            param_ranges = dead_zone.get("parameter_ranges", None)
            
            if not toxic_params:
                continue
            
            distance = ResearchIntelligenceEngine._calculate_parameter_distance(
                proposed_parameters, toxic_params, param_ranges
            )
            
            if distance < closest_distance:
                closest_distance = distance
                closest_zone = dead_zone
            
            if distance <= radius:
                return {
                    "is_dead_zone": True,
                    "matched_signature": signature,
                    "reason": f"{reason} (distance: {distance:.4f}, radius: {radius})",
                    "distance": round(distance, 4),
                    "toxic_region_score": round(1.0 - (distance / radius), 4) if radius > 0 else 1.0
                }

        return {
            "is_dead_zone": False, 
            "matched_signature": None, 
            "reason": None, 
            "distance": round(closest_distance, 4) if closest_distance != float('inf') else None
        }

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
        Penaliza fortemente setups que desabam no OOS e que são caros de encontrar.
        """
        temporal_robustness = min(is_sharpe, oos_sharpe) * max(0, decay_ratio)
        portfolio_contribution = temporal_robustness * (effective_diversification / 10.0)
        cost_penalty = 1.0 if computational_cost <= 0 else (1.0 / (1.0 + math.log10(max(1, computational_cost))))
        scientific_score = portfolio_contribution * cost_penalty
        return round(scientific_score, 4)
