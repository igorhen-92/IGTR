import random
from typing import List, Dict, Any
from src.core.contracts import RobustnessPack

class RobustezPro:
    """
    IGTR Universal Library: RobustezPro.
    Role: Strategic Robustness Audit.
    Governance: LOCKED (Wave 1.4 Approved)
    Version: 1.5.0
    """

    def __init__(self):
        self.version = "1.5.0"
        self.status = "LOCKED"

    @staticmethod
    def test_robustness(equity_curve: List[float], iterations: int = 100) -> Dict[str, Any]:
        """
        Performs Monte Carlo and Stress Testing to measure strategy stability.
        Blueprint Universal 3.10: Window, Regime, and Parameter stability.
        """
        if not equity_curve or len(equity_curve) < 5: 
            return {"monteCarloStability": 0.0, "outlierResistance": 0.0, "noiseImpact": 0.0, "status": "INSUFFICIENT_DATA"}
        
        returns = [equity_curve[i]/equity_curve[i-1] - 1 for i in range(1, len(equity_curve))]
        final_values = []
        
        # 1. Monte Carlo Simulation (Bootstrap)
        for _ in range(iterations):
            sim_returns = random.choices(returns, k=len(returns))
            val = 1.0
            for r in sim_returns: val *= (1 + r)
            final_values.append(val)
            
        # 2. Stability Factor: Variance of outcomes under noise
        avg_outcome = sum(final_values) / len(final_values)
        stress_outcome = min(final_values) # Worst case scenario
        
        # Stability Score (0.0 to 1.0): Measure of edge preservation
        stability = round(max(0, 1 - (abs(avg_outcome - stress_outcome) / avg_outcome)), 4) if avg_outcome != 0 else 0
        
        # 3. Noise Impact: Comparison between avg and original (simplified proxy)
        original_val = 1.0
        for r in returns: original_val *= (1 + r)
        noise_impact = round(abs(avg_outcome - original_val) / original_val, 4) if original_val != 0 else 1.0
        
        result = {
            "monteCarloStability": stability,
            "outlierResistance": round(1 - (max(returns) - min(returns)), 4) if returns else 1.0,
            "noiseImpact": noise_impact,
            "status": "VALIDATED" if stability > 0.6 else "FRAGILE"
        }
        
        # Governance Enforcement: Validate Output Contract
        return RobustnessPack(**result).model_dump()
