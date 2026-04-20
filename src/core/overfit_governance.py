from typing import Dict, Any
import datetime

class OverfitGovernanceRegistry:
    """
    Trilha Permanente de Proteção Anti-Overfit e Tracking OOS Institucional.
    Analisa métricas de setups rodando Live.
    """
    def __init__(self):
        self.version = "1.0.0"

    def analyze_live_drift(self, setup_id: str, is_metrics: Dict[str, Any], oos_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compara as métricas In-Sample (históricas/treino) com as Out-of-Sample (Live/Paper)
        """
        if not is_metrics or not oos_metrics:
            return {"status": "INSUFFICIENT_DATA"}
            
        edge_expected = is_metrics.get("profit_factor", 1.0)
        edge_realized = oos_metrics.get("profit_factor", 1.0)
        
        expected_winrate = is_metrics.get("win_rate", 0.5)
        realized_winrate = oos_metrics.get("win_rate", 0.5)
        
        pf_drift = (edge_realized - edge_expected) / max(edge_expected, 0.01)
        wr_drift = (realized_winrate - expected_winrate) / max(expected_winrate, 0.01)

        decision = "MANTER"
        alert_level = "GREEN"
        
        # Regras estritas
        if edge_realized < 1.0 and expected_winrate > 0.4:
            # Perdeu totalmente o edge
            decision = "REBAIXAR"
            alert_level = "RED"
        elif pf_drift < -0.3:
            # Caiu mais de 30% em relação ao esperado
            decision = "RE-EVOLUIR"
            alert_level = "ORANGE"
        elif wr_drift < -0.2:
            # Winrate caindo massivamente
            decision = "CONGELAR"
            alert_level = "YELLOW"
            
        return {
            "setup_id": setup_id,
            "analysis_time": datetime.datetime.now().isoformat(),
            "edge_expected": round(edge_expected, 2),
            "edge_realized": round(edge_realized, 2),
            "profit_factor_drift_pct": round(pf_drift * 100, 2),
            "winrate_drift_pct": round(wr_drift * 100, 2),
            "alert_level": alert_level,
            "recommendation": decision
        }
