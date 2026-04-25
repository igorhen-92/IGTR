"""
IGTR Hard Enforcement V3 — Trading Council Test Suite
Unit tests for all 10 agents + integration test for full council.
"""
import pytest
from src.core.trading_council_engine import (
    TradingCouncilEngine, CouncilVerdict,
    QuantResearchAgent, PortfolioManagerAgent, RiskManagerAgent,
    MicrostructureAgent, BehavioralFinanceAgent, ExecutionSpecialist,
    MacroAnalyst, AIStrategyAgent, HedgeFundSimulator, ProprietaryTrader
)
from src.core.metrics.metrics_120_engine import Metrics120Engine


@pytest.fixture
def good_trades():
    """Trades com perfil saudável."""
    trades = []
    pnls = [200, -80, 300, -60, 250, -90, 400, -50, 150, -70,
            180, -40, 350, -100, 220, -55, 280, -75, 190, -65]
    for i, pnl in enumerate(pnls):
        trades.append({
            "pnl_brl": pnl, "pnl_pct": pnl / 15000 * 100,
            "exit_time": f"2025-01-{(i % 28) + 1:02d}T16:00:00",
            "exit_type": "TARGET" if pnl > 0 else "STOP",
            "duration_bars": 5, "regime": "UPTREND",
            "mae": abs(pnl * 0.1), "mfe": abs(pnl * 1.2),
            "entry_price": 25.0, "qty": 100,
        })
    return trades


@pytest.fixture
def bad_trades():
    """Trades com perfil ruim."""
    return [{"pnl_brl": -100, "pnl_pct": -0.67, "exit_time": f"2025-01-{i+1:02d}T16:00:00",
             "exit_type": "STOP", "regime": "SHOCK", "entry_price": 25.0, "qty": 100}
            for i in range(15)]


@pytest.fixture
def good_metrics(good_trades):
    return Metrics120Engine.compute_all(good_trades)


@pytest.fixture
def bad_metrics(bad_trades):
    return Metrics120Engine.compute_all(bad_trades)


class TestIndividualAgents:
    """Testa cada agente individualmente."""

    AGENTS = [
        QuantResearchAgent(), PortfolioManagerAgent(), RiskManagerAgent(),
        MicrostructureAgent(), BehavioralFinanceAgent(), ExecutionSpecialist(),
        MacroAnalyst(), AIStrategyAgent(), HedgeFundSimulator(), ProprietaryTrader()
    ]

    @pytest.mark.parametrize("agent", AGENTS, ids=lambda a: a.name)
    def test_agent_returns_opinion(self, agent, good_metrics, good_trades):
        opinion = agent.analyze(good_metrics, good_trades, "UPTREND", {"max_capital": 15000})
        assert opinion.agent_name == agent.name
        assert isinstance(opinion.approval, bool)
        assert 0 <= opinion.score <= 100
        assert isinstance(opinion.risks, list)

    @pytest.mark.parametrize("agent", AGENTS, ids=lambda a: a.name)
    def test_agent_handles_bad_data(self, agent, bad_metrics, bad_trades):
        opinion = agent.analyze(bad_metrics, bad_trades, "SHOCK", {"max_capital": 15000})
        assert opinion.agent_name == agent.name
        assert 0 <= opinion.score <= 100


class TestTradingCouncilIntegration:
    """Testa o conselho completo."""

    def test_council_returns_verdict(self, good_metrics, good_trades):
        verdict = TradingCouncilEngine.convene_council(good_metrics, good_trades)
        assert isinstance(verdict, CouncilVerdict)
        assert verdict.total_agents == 10
        assert verdict.approvals + verdict.rejections == 10
        assert verdict.consensus in ["APPROVED", "REJECTED", "SPLIT"]

    def test_council_good_trades_likely_approved(self, good_metrics, good_trades):
        verdict = TradingCouncilEngine.convene_council(good_metrics, good_trades, "UPTREND")
        assert verdict.avg_score > 40  # Good trades should score decently

    def test_council_bad_trades_likely_rejected(self, bad_metrics, bad_trades):
        verdict = TradingCouncilEngine.convene_council(bad_metrics, bad_trades, "SHOCK")
        # All losses should trigger many risk flags
        assert len(verdict.critical_risks) > 0

    def test_council_generates_ai_input(self, good_metrics, good_trades):
        verdict = TradingCouncilEngine.convene_council(good_metrics, good_trades)
        assert len(verdict.council_input_for_ai) > 100
        assert "TRADING COUNCIL VERDICT" in verdict.council_input_for_ai
        assert verdict.consensus in verdict.council_input_for_ai

    def test_council_10_agent_opinions(self, good_metrics, good_trades):
        verdict = TradingCouncilEngine.convene_council(good_metrics, good_trades)
        assert len(verdict.agent_opinions) == 10

    def test_council_verdict_serializable(self, good_metrics, good_trades):
        import json
        verdict = TradingCouncilEngine.convene_council(good_metrics, good_trades)
        # Must be JSON serializable for DB storage
        json_str = json.dumps({
            "consensus": verdict.consensus,
            "avg_score": verdict.avg_score,
            "approvals": verdict.approvals,
            "rejections": verdict.rejections,
            "critical_risks": verdict.critical_risks,
            "agent_opinions": verdict.agent_opinions,
        })
        assert len(json_str) > 0
