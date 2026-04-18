from typing import Dict, Any
from src.core.contracts_v2 import PoliticaRiscoProOutput, SystemMetadata

class PoliticaRiscoPro:
    """
    IGTR Universal Library: PoliticaRiscoPro.
    Role: Institutional Risk Enforcement.
    Faz: Exposure limits, Loss guards, Risk adjustment logic.
    Nao Faz: Strategy logic, Execution, PnL calc (reads it).
    """

    def __init__(self, metadata: SystemMetadata):
        self.metadata = metadata

    def execute(self, portfolio_snapshot: Dict[str, Any], limits: Dict[str, Any]) -> Dict[str, Any]:
        """
        Hardened risk evaluation against institutional limits.
        """
        total_exposure = portfolio_snapshot.get("total_exposure", 0.0)
        max_exposure = limits.get("max_exposure", 20000.0)
        current_drawdown = portfolio_snapshot.get("drawdown", 0.0)
        
        risk_budget = max(0.0, max_exposure - total_exposure)
        risk_class = "NORMAL"
        if current_drawdown > 0.05:
            risk_class = "DEFENSIVE"
            risk_budget *= 0.5
        
        output = {
            "metadata": self.metadata,
            "riskBudget": round(risk_budget, 2),
            "riskBudgetPct": round((risk_budget / max_exposure) * 100, 2) if max_exposure > 0 else 0.0,
            "riskClass": risk_class,
            "sizeMode": "STANDARD" if risk_class == "NORMAL" else "REDUCED",
            "hardCapTrade": 5000.0, # Institutional Cap per Asset
            "riskFragilityAdjustment": 1.0,
            "riskStabilityAdjustment": 1.0,
            "riskAsymmetryAdjustment": 1.0
        }
        
        return PoliticaRiscoProOutput(**output).model_dump()
