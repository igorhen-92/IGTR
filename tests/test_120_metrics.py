"""
IGTR Hard Enforcement V3 — 120 Metrics Test Suite
Unit + Manual Validation (Sharpe, PF, MaxDD)
"""
import pytest
import math
import numpy as np
from src.core.metrics.metrics_120_engine import Metrics120Engine


@pytest.fixture
def sample_trades():
    """30 trades reais simulados com distribuição institucional."""
    trades = []
    pnls = [120, -80, 200, -50, 150, -100, 300, -60, 90, -40,
            180, -70, 250, -90, 110, -55, 400, -120, 160, -45,
            220, -85, 130, -65, 350, -110, 140, -75, 280, -95]
    for i, pnl in enumerate(pnls):
        trades.append({
            "pnl_brl": pnl,
            "pnl_pct": pnl / 15000 * 100,
            "entry_time": f"2025-01-{(i % 28) + 1:02d}T10:00:00",
            "exit_time": f"2025-01-{(i % 28) + 1:02d}T16:00:00",
            "exit_type": "TARGET" if pnl > 0 else "STOP",
            "duration_bars": 5 + i % 10,
            "regime": "UPTREND" if i % 3 != 0 else "SIDEWAYS",
            "mae": abs(pnl * 0.3) if pnl < 0 else abs(pnl * 0.1),
            "mfe": abs(pnl * 1.2) if pnl > 0 else abs(pnl * 0.2),
            "entry_price": 25.0 + i * 0.1,
            "qty": 100,
        })
    return trades


class TestMetrics120Completeness:
    """Verifica que TODAS as 120 métricas são retornadas."""

    def test_returns_6_groups(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        assert "performance" in result
        assert "risk" in result
        assert "context" in result
        assert "execution" in result
        assert "liquidity" in result
        assert "overfitting_governance" in result

    def test_each_group_has_20_metrics(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        for group_name in ["performance", "risk", "context", "execution", "liquidity", "overfitting_governance"]:
            group = result[group_name]
            assert len(group) >= 20, f"{group_name} tem apenas {len(group)} métricas (esperado >=20)"

    def test_total_120_metrics(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        total = sum(len(result[g]) for g in ["performance", "risk", "context", "execution", "liquidity", "overfitting_governance"])
        assert total >= 120, f"Total de métricas: {total} (esperado >=120)"

    def test_meta_reports_120(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        assert result["_meta"]["total_metrics"] == 120

    def test_no_none_values(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        for group_name in ["performance", "risk"]:
            for k, v in result[group_name].items():
                assert v is not None, f"{group_name}.{k} is None"


class TestMetrics120ManualValidation:
    """Validação manual de 3 métricas contra cálculo bruto."""

    def test_sharpe_ratio_manual(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        pnls = [t["pnl_brl"] for t in sample_trades]
        equity = [15000.0]
        for p in pnls:
            equity.append(equity[-1] + p)
        rets = np.diff(equity) / np.array(equity[:-1])
        manual_sharpe = (np.mean(rets) / np.std(rets)) * math.sqrt(252)
        engine_sharpe = result["risk"]["sharpe_ratio"]
        assert abs(engine_sharpe - manual_sharpe) < 0.01, f"Sharpe mismatch: engine={engine_sharpe}, manual={manual_sharpe:.4f}"

    def test_profit_factor_manual(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        pnls = [t["pnl_brl"] for t in sample_trades]
        gp = sum(p for p in pnls if p > 0)
        gl = abs(sum(p for p in pnls if p <= 0))
        manual_pf = gp / gl if gl > 0 else 99.0
        engine_pf = result["performance"]["profit_factor"]
        assert abs(engine_pf - manual_pf) < 0.01, f"PF mismatch: engine={engine_pf}, manual={manual_pf:.4f}"

    def test_max_drawdown_manual(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        pnls = [t["pnl_brl"] for t in sample_trades]
        equity = [15000.0]
        for p in pnls:
            equity.append(equity[-1] + p)
        eq = np.array(equity)
        pk = np.maximum.accumulate(eq)
        manual_mdd = float(np.max((pk - eq) / np.where(pk > 0, pk, 1))) * 100
        engine_mdd = result["risk"]["max_drawdown_pct"]
        assert abs(engine_mdd - manual_mdd) < 0.1, f"MDD mismatch: engine={engine_mdd}, manual={manual_mdd:.2f}"

    def test_validate_3_method(self, sample_trades):
        result = Metrics120Engine.compute_all(sample_trades)
        validation = Metrics120Engine.validate_3_metrics_manual(result, sample_trades)
        assert validation["sharpe"]["match"], f"Sharpe validation failed: {validation['sharpe']}"
        assert validation["profit_factor"]["match"], f"PF validation failed: {validation['profit_factor']}"
        assert validation["max_drawdown_pct"]["match"], f"MDD validation failed: {validation['max_drawdown_pct']}"


class TestMetrics120EdgeCases:
    """Testes de borda."""

    def test_empty_trades(self):
        result = Metrics120Engine.compute_all([])
        assert result["_meta"]["trades_analyzed"] == 0

    def test_single_trade(self):
        result = Metrics120Engine.compute_all([{"pnl_brl": 100, "pnl_pct": 0.67}])
        assert result["performance"]["win_rate_pct"] == 100.0

    def test_all_losses(self):
        trades = [{"pnl_brl": -100, "pnl_pct": -0.67} for _ in range(10)]
        result = Metrics120Engine.compute_all(trades)
        assert result["performance"]["win_rate_pct"] == 0.0
        assert result["performance"]["profit_factor"] == 0.0

    def test_all_wins(self):
        trades = [{"pnl_brl": 100, "pnl_pct": 0.67} for _ in range(10)]
        result = Metrics120Engine.compute_all(trades)
        assert result["performance"]["win_rate_pct"] == 100.0
