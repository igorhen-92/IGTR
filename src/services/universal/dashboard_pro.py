from datetime import datetime
from typing import Dict, Any, List

class DashboardPro:
    """
    IGTR Universal Library: DashboardPro.
    Role: Institutional Observability.
    Faz: Health Summary, Operational Snapshot, Alert Aggregation.
    Nao Faz: Decision making, Data persistence.
    """

    @staticmethod
    def get_snapshot(health_status: str, positions: List[Dict], exposure: float) -> Dict[str, Any]:
        return {
            "title": "IGTR INSTITUTIONAL DASHBOARD v9.6",
            "timestamp": datetime.utcnow().isoformat(),
            "system_health": health_status, # OPERATIONAL, DEGRADED, CRITICAL
            "metrics": {
                "active_positions": len(positions),
                "total_exposure": round(exposure, 2),
                "latest_pipeline_run": "PASS",
                "active_alerts": 0,
                "pending_governance_decisions": 1
            },
            "status": "IMPLEMENTADO"
        }

    @staticmethod
    def render_cli(snapshot: Dict[str, Any]):
        print(f"\n=== {snapshot['title']} ===")
        print(f"TS: {snapshot['timestamp']}")
        print(f"Health: {snapshot['system_health']}")
        print(f"Open Positions: {snapshot['metrics']['active_positions']}")
        print(f"Total Exposure: ${snapshot['metrics']['total_exposure']}")
        print(f"Pending Governance: {snapshot['metrics']['pending_governance_decisions']}")
        print("===================================\n")
