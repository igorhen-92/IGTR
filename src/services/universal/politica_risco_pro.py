from typing import Dict, Any

class PoliticaRiscoPro:
    """
    IGTR Universal Library: PoliticaRiscoPro.
    Role: Institutional Risk Enforcement.
    Faz: Exposure limits, Loss guards, Risk adjustment logic.
    Nao Faz: Strategy logic, Execution, PnL calc (reads it).
    """

    @staticmethod
    def evaluate_risk(portfolio_snapshot: Dict[str, Any], limits: Dict[str, Any]) -> Dict[str, Any]:
        """
        Hardened risk evaluation against institutional limits.
        """
        total_exposure = portfolio_snapshot.get("total_exposure", 0.0)
        max_exposure = limits.get("max_exposure", 20000.0) # Institutional Wave 2.0 Hard Cap
        current_drawdown = portfolio_snapshot.get("drawdown", 0.0)
        max_drawdown = limits.get("max_drawdown", 0.1) # 10%
        
        violation = False
        level = "NORMAL"
        
        if total_exposure > max_exposure:
            violation = True
            level = "CRITICAL (Limit Breach)"
        elif current_drawdown > max_drawdown:
            violation = True
            level = "WARNING (Drawdown Breach)"
            
        return {
            "riskViolationLevel": level,
            "exposureStatus": "OVERHEAD" if total_exposure > max_exposure else "SAFE",
            "suggestedAdjustment": "REDUCE_EXPOSURE" if violation else "MAINTAIN",
            "metrics": {
                "exposure_pct": round((total_exposure / max_exposure) * 100, 2),
                "dd_pct": round(current_drawdown * 100, 2)
            }
        }
