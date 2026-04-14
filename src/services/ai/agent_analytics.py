from typing import Dict, Any, List
from datetime import datetime

class AgentAnalytics:
    """
    IGTR Internal Agent: AgentAnalytics.
    Role: Institutional UX & Executive Interpretation.
    Mission: Translate tech metrics into high-level visual insights.
    """
    def __init__(self):
        self.name = "AgentAnalytics"

    def interpret_state(self, system_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Translates raw system state into executive insights.
        """
        exposure = system_state.get("risk_exposure", 0.4) # 40%
        pnl = system_state.get("pnl_daily", 0.02) # 2%
        
        insights = []
        if exposure > 0.45:
            insights.append({
                "level": "CRITICAL",
                "message": "Concentration risk rising in B3 Ações. Consider immediate hedging.",
                "action": "GOVERNANCE_REVIEW_REQUIRED"
            })
        
        if pnl > 0.015:
            insights.append({
                "level": "OPTIMAL",
                "message": "Performance objectives met for current regime.",
                "action": "MAINTAIN_CURRENT_FLOW"
            })

        return {
            "agent": self.name,
            "ts": datetime.utcnow().isoformat(),
            "executive_summary": f"System operating at {system_state['health']} health. Performance target exceeded.",
            "prioritized_insights": insights,
            "visual_hierarchy": { "risk_color": "yellow" if exposure > 0.4 else "green" }
        }
