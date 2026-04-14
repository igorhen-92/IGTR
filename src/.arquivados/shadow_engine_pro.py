import random
from typing import List, Dict, Any
from datetime import datetime, timedelta

class ShadowEnginePro:
    """
    IGTR Shadow Mode Engine.
    Role: End-to-End Edge Validation.
    Flow: Candidate -> Shadow -> Promotion.
    """
    def __init__(self):
        self.shadow_pool = []
        self._tracked_metrics = {}

    def add_to_shadow(self, setup_variant: Dict[str, Any]):
        setup_id = setup_variant.get("exit_criteria", {}).get("variant_id", random.randint(100, 999))
        self.shadow_pool.append({
            "id": setup_id,
            "setup": setup_variant,
            "entry_ts": datetime.utcnow().isoformat(),
            "status": "TRACKING"
        })
        self._tracked_metrics[setup_id] = {"pnl": 0.0, "trades": 0, "max_dd": 0.0}
        return setup_id

    def update_shadow_metrics(self):
        """
        Simulates real-time tracking of shadow performance.
        """
        for setup_id in self._tracked_metrics:
            # Simulated performance drift
            change = random.uniform(-0.01, 0.02)
            self._tracked_metrics[setup_id]["pnl"] += change
            self._tracked_metrics[setup_id]["trades"] += 1
            if self._tracked_metrics[setup_id]["pnl"] < self._tracked_metrics[setup_id]["max_dd"]:
                self._tracked_metrics[setup_id]["max_dd"] = self._tracked_metrics[setup_id]["pnl"]

    def reconcile_d1(self, realized_data: Dict[str, float]):
        """
        Board V14.8: Reconciliação Factual D-1.
        Compara o PnL projetado pelo Forward Engine vs o Realizado no pregão anterior.
        """
        reconciliation_log = []
        for setup_id, realized_pnl in realized_data.items():
            if setup_id in self._tracked_metrics:
                projected = self._tracked_metrics[setup_id]["pnl"]
                drift = realized_pnl - projected
                self._tracked_metrics[setup_id]["realized_pnl"] = realized_pnl
                self._tracked_metrics[setup_id]["drift_bps"] = (drift / abs(projected if projected != 0 else 1)) * 10000
                
                reconciliation_log.append({
                    "setup_id": setup_id,
                    "date": (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d"),
                    "projected": round(projected, 2),
                    "realized": round(realized_pnl, 2),
                    "drift": round(drift, 2),
                    "status": "STABLE" if abs(drift) < 0.02 else "DRIFT_DETECTED"
                })
        return reconciliation_log

    def get_shadow_report(self) -> List[Dict[str, Any]]:
        report = []
        for setup in self.shadow_pool:
            metrics = self._tracked_metrics.get(setup["id"], {})
            report.append({
                "id": setup["id"],
                "pnl_sim": round(metrics.get("pnl", 0) * 100, 2),
                "pnl_real": round(metrics.get("realized_pnl", 0) * 100, 2),
                "drift_bps": round(metrics.get("drift_bps", 0), 2),
                "trades": metrics.get("trades", 0),
                "status": setup["status"]
            })
        return report
