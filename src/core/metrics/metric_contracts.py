from datetime import datetime
from src.core.metrics.metric_registry import METRIC_REGISTRY

class MetricBreachProtocol:
    """W4.1: Gerencia violações de contratos métricos e ações automáticas."""
    
    @staticmethod
    def evaluate_setup(setup_id: str, current_metrics: dict) -> dict:
        breaches = []
        verdict = "APPROVED"
        
        for metric_id, value in current_metrics.items():
            if metric_id in METRIC_REGISTRY:
                spec = METRIC_REGISTRY[metric_id]
                
                # Check Critical (Hard Block)
                if "threshold_critical" in spec:
                    if value <= spec["threshold_critical"] if "Ratio" in metric_id or "Expectancy" in metric_id else value >= spec["threshold_critical"]:
                        breaches.append({"metric": metric_id, "val": value, "level": "CRITICAL"})
                        verdict = "REJECTED"
                
                # Check Warning
                elif "threshold_warning" in spec:
                     if value <= spec["threshold_warning"] if "Ratio" in metric_id or "Expectancy" in metric_id else value >= spec["threshold_warning"]:
                        breaches.append({"metric": metric_id, "val": value, "level": "WARNING"})
                        if verdict != "REJECTED":
                            verdict = "PENDING_REVIEW"

        return {
            "verdict": verdict,
            "breaches": breaches,
            "timestamp": datetime.now().isoformat()
        }

class DriftWatch:
    """Monitora degradação de performance entre In-Sample e Out-of-Sample."""
    @staticmethod
    def calculate_drift(is_metric: float, oos_metric: float) -> float:
        if is_metric == 0: return 1.0
        return abs(is_metric - oos_metric) / is_metric
