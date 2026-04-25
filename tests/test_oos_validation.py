"""
IGTR Hard Enforcement V3 — OOS Validation + Drift Detection Tests
"""
import pytest
import numpy as np
from src.core.metrics.metrics_120_engine import Metrics120Engine
from src.core.trade_metrics_compiler import TradeMetricsCompiler


@pytest.fixture
def is_oos_trades():
    """60 IS trades + 40 OOS trades com degradação controlada."""
    is_trades = [{"pnl_brl": 150 + np.random.randn() * 30, "pnl_pct": 1.0,
                  "exit_time": f"2024-{m:02d}-{d:02d}T16:00:00"}
                 for m in range(1, 7) for d in range(1, 11)]
    oos_trades = [{"pnl_brl": 80 + np.random.randn() * 50, "pnl_pct": 0.53,
                   "exit_time": f"2024-{m:02d}-{d:02d}T16:00:00"}
                  for m in range(7, 11) for d in range(1, 11)]
    return is_trades, oos_trades


class TestOOSValidation:
    """Valida consistência IS/OOS."""

    def test_is_oos_split_works(self, is_oos_trades):
        is_t, oos_t = is_oos_trades
        result = TradeMetricsCompiler.compile_is_oos(is_t, oos_t)
        assert "is_metrics" in result
        assert "oos_metrics" in result
        assert "consistency_oos" in result

    def test_degradation_detected(self, is_oos_trades):
        is_t, oos_t = is_oos_trades
        all_trades = is_t + oos_t
        metrics = Metrics120Engine.compute_all(all_trades)
        deg = metrics["overfitting_governance"]["is_oos_degradation_pct"]
        # OOS has lower avg PnL, so degradation should be positive
        assert deg >= 0, f"Degradation should be >= 0, got {deg}"

    def test_walk_forward_efficiency(self, is_oos_trades):
        is_t, oos_t = is_oos_trades
        all_trades = is_t + oos_t
        metrics = Metrics120Engine.compute_all(all_trades)
        wf = metrics["overfitting_governance"]["walk_forward_efficiency_pct"]
        assert isinstance(wf, float)


class TestDriftDetection:
    """Testa detecção de drift estatístico."""

    def test_drift_score_computed(self):
        trades = [{"pnl_brl": 100 + i * 2, "pnl_pct": 0.67, "exit_time": f"2025-01-{(i%28)+1:02d}T16:00:00"}
                  for i in range(30)]
        metrics = Metrics120Engine.compute_all(trades)
        drift = metrics["overfitting_governance"]["drift_detection_score"]
        assert isinstance(drift, (int, float))

    def test_stable_system_low_drift(self):
        # All trades identical = no drift
        trades = [{"pnl_brl": 100, "pnl_pct": 0.67, "exit_time": f"2025-01-{(i%28)+1:02d}T16:00:00"}
                  for i in range(30)]
        metrics = Metrics120Engine.compute_all(trades)
        drift = metrics["overfitting_governance"]["drift_detection_score"]
        assert drift == 0.0 or drift < 10, f"Drift too high for stable system: {drift}"

    def test_parameter_sensitivity(self):
        trades = [{"pnl_brl": np.random.randn() * 200, "pnl_pct": 1.0,
                   "exit_time": f"2025-01-{(i%28)+1:02d}T16:00:00"} for i in range(50)]
        metrics = Metrics120Engine.compute_all(trades)
        sens = metrics["overfitting_governance"]["parameter_sensitivity_pct"]
        assert isinstance(sens, (int, float))
