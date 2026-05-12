import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ReconciliationEngine:
    """
    Motor de Reconciliação Forense.
    Compara Signal vs Fill, detecta ghost orders, orphan fills, execution drift.
    """
    
    DRIFT_THRESHOLD_PCT = 0.005  # 0.5% de drift tolerável
    
    @staticmethod
    def reconcile_signal_vs_fill(
        signal_price: float,
        fill_price: Optional[float],
        signal_qty: float,
        fill_qty: Optional[float]
    ) -> Dict[str, Any]:
        """Compara o que foi pedido vs o que foi executado."""
        
        if fill_price is None or fill_qty is None:
            return {
                "status": "GHOST_ORDER",
                "drift_pct": None,
                "details": "Order submitted but no fill received"
            }
        
        # Price drift
        price_drift = abs(fill_price - signal_price) / signal_price if signal_price > 0 else 0
        
        # Quantity drift
        qty_drift = abs(fill_qty - signal_qty) / signal_qty if signal_qty > 0 else 0
        
        if price_drift > ReconciliationEngine.DRIFT_THRESHOLD_PCT:
            return {
                "status": "DRIFT",
                "drift_pct": round(price_drift * 100, 4),
                "details": f"Price drift: intended {signal_price} vs fill {fill_price} ({price_drift:.4%})"
            }
        
        if qty_drift > 0.01:  # > 1% qty mismatch
            return {
                "status": "PARTIAL_FILL",
                "drift_pct": round(qty_drift * 100, 4),
                "details": f"Qty drift: intended {signal_qty} vs fill {fill_qty}"
            }
        
        return {
            "status": "MATCHED",
            "drift_pct": round(price_drift * 100, 4),
            "details": "Signal and fill matched within tolerance"
        }

    @staticmethod
    def detect_anomalies(
        signals_count: int,
        fills_count: int,
        avg_latency_ms: float,
        avg_slippage_bps: float
    ) -> Dict[str, Any]:
        """
        Detecta anomalias operacionais baseado em métricas agregadas.
        Retorna severity e scores.
        """
        anomalies = []
        severity = "LOW"
        
        # Orphan fills (mais fills que sinais)
        if fills_count > signals_count:
            anomalies.append(f"ORPHAN_FILLS: {fills_count - signals_count} fills sem sinal correspondente")
            severity = "HIGH"
        
        # Ghost orders (mais sinais que fills, excluindo rejeições)
        ghost_ratio = (signals_count - fills_count) / signals_count if signals_count > 0 else 0
        if ghost_ratio > 0.2:
            anomalies.append(f"HIGH_REJECTION_RATE: {ghost_ratio:.0%} dos sinais não geraram fill")
            severity = max(severity, "MEDIUM")
        
        # Latency anomaly
        if avg_latency_ms > 500:
            anomalies.append(f"HIGH_LATENCY: {avg_latency_ms:.0f}ms (threshold: 500ms)")
            severity = "HIGH" if avg_latency_ms > 1000 else max(severity, "MEDIUM")
        
        # Slippage anomaly
        if avg_slippage_bps > 20:
            anomalies.append(f"HIGH_SLIPPAGE: {avg_slippage_bps:.1f}bps (threshold: 20bps)")
            severity = "CRITICAL" if avg_slippage_bps > 50 else max(severity, "HIGH")
        
        return {
            "has_anomalies": len(anomalies) > 0,
            "severity": severity,
            "anomaly_count": len(anomalies),
            "anomalies": anomalies,
            "action": "OPERATIONAL_FREEZE" if severity == "CRITICAL" else "ALERT_OPERATOR" if severity == "HIGH" else "LOG"
        }
