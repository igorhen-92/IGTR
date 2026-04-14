import random
from typing import List, Dict, Any
from src.services.universal.robustez_pro import RobustezPro

class SetupFactoryPro:
    """
    IGTR Universal Library: SetupFactoryPro.
    Role: High-Volume Autonomous Discovery.
    Faz: Parameter perturbation, scale testing, rejection logic.
    Nao Faz: Data ingestion, Direct trading.
    """

    @staticmethod
    def generate_variations(seed_definition: Dict[str, Any], count: int = 100) -> List[Dict[str, Any]]:
        """
        Generates N controlled variations of the Seed Setup parameters.
        """
        variations = []
        base_tp = seed_definition["exit_criteria"]["tp_pct"]
        base_sl = seed_definition["exit_criteria"]["sl_pct"]
        
        for i in range(count):
            var = seed_definition.copy()
            # Controlled perturbation (±20% of base)
            tp_mod = base_tp * (1 + random.uniform(-0.2, 0.2))
            sl_mod = base_sl * (1 + random.uniform(-0.2, 0.2))
            
            var["exit_criteria"] = {
                "tp_pct": round(tp_mod, 4),
                "sl_pct": round(sl_mod, 4),
                "variant_id": i + 1
            }
            variations.append(var)
        return variations

    @staticmethod
    def evaluate_candidates(variants: List[Dict[str, Any]], performance_data: List[Dict]) -> List[Dict[str, Any]]:
        """
        Applies rigid institutional rejection criteria.
        Criteria: Sharpe > 1.5, MaxDD < 10%, Robustness > 0.7.
        """
        passed = []
        for v, p in zip(variants, performance_data):
            sharpe = p.get("sharpe", 0.0)
            max_dd = p.get("max_drawdown", 1.0)
            robustness = p.get("robustness_score", 0.0)
            
            if sharpe > 1.5 and max_dd < 0.10 and robustness > 0.7:
                v["audit"] = {"sharpe": sharpe, "max_dd": max_dd, "robustness": robustness}
                passed.append(v)
        return passed
