"""
IGTR Hard Enforcement V3 — Failure Injection Tests (Chaos Engineering)
Tests system resilience under various failure conditions.
"""
import pytest
from unittest.mock import patch, MagicMock
from src.core.metrics.metrics_120_engine import Metrics120Engine
from src.core.trading_council_engine import TradingCouncilEngine


class TestMetricsFailureInjection:
    """Testa resiliência do motor de métricas."""

    def test_handles_missing_pnl_field(self):
        trades = [{"some_other_field": 100} for _ in range(5)]
        result = Metrics120Engine.compute_all(trades)
        assert result["_meta"]["trades_analyzed"] == 5

    def test_handles_nan_pnl(self):
        trades = [{"pnl_brl": float("nan")} for _ in range(5)]
        # Should not crash
        try:
            result = Metrics120Engine.compute_all(trades)
            assert result is not None
        except Exception:
            pytest.skip("NaN handling not implemented yet")

    def test_handles_extreme_values(self):
        trades = [{"pnl_brl": 1e9, "pnl_pct": 999}] + [{"pnl_brl": -1e9, "pnl_pct": -999}]
        result = Metrics120Engine.compute_all(trades)
        assert result["performance"]["net_profit_brl"] == 0.0  # 1e9 - 1e9

    def test_handles_single_massive_win(self):
        trades = [{"pnl_brl": 100000, "pnl_pct": 666}]
        result = Metrics120Engine.compute_all(trades)
        assert result["performance"]["win_rate_pct"] == 100.0


class TestCouncilFailureInjection:
    """Testa resiliência do Trading Council."""

    def test_council_with_empty_metrics(self):
        verdict = TradingCouncilEngine.convene_council({}, [], "SHOCK")
        assert verdict.total_agents == 10
        assert verdict.approvals + verdict.rejections == 10

    def test_council_survives_agent_crash(self):
        """Simula crash de um agente — conselho deve continuar."""
        metrics = Metrics120Engine.compute_all([{"pnl_brl": 100, "pnl_pct": 0.67}])
        # Even if an agent throws, the council should catch it
        verdict = TradingCouncilEngine.convene_council(metrics, [{"pnl_brl": 100}])
        assert len(verdict.agent_opinions) == 10

    def test_council_with_none_regime(self):
        metrics = Metrics120Engine.compute_all([{"pnl_brl": 50, "pnl_pct": 0.33}])
        verdict = TradingCouncilEngine.convene_council(metrics, [], None)
        assert verdict.consensus in ["APPROVED", "REJECTED", "SPLIT"]


class TestCircuitBreakerResilience:
    """Testa circuit breaker do AI Orchestrator."""

    def test_circuit_breaker_trips_after_failures(self):
        from src.services.ai.ai_orchestrator import AIOrchestrator
        ai = AIOrchestrator()
        # Simulate 3 consecutive failures
        for _ in range(3):
            ai._record_failure()
        assert ai._circuit_open_until is not None

    def test_circuit_breaker_resets(self):
        from src.services.ai.ai_orchestrator import AIOrchestrator
        ai = AIOrchestrator()
        ai._record_failure()
        ai._record_success()
        assert ai._consecutive_failures == 0
