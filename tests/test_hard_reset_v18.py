import pytest
from src.core.metrics.metrics_120_engine import Metrics120Engine
from src.core.trading_council_engine import TradingCouncilEngine, CouncilVerdict
from src.core.execution.d_plus_1_tracker import DPlus1Tracker
from src.workers.diagnostic_agent import SystemicDiagnosticAgent

def test_metrics_validator_success():
    """Testa se métricas completas passam no gate"""
    mock_120 = {"performance": {str(i): i for i in range(30)}, "risk": {str(i): i for i in range(30)}, "context": {str(i): i for i in range(30)}, "execution": {str(i): i for i in range(30)}}
    # 120 métricas exatas
    assert Metrics120Engine.validate_metrics(mock_120) is True

def test_metrics_validator_failure():
    """Testa o HARD_ERROR de métricas incompletas"""
    mock_incompletas = {"performance": {"a": 1}}
    with pytest.raises(ValueError, match="HARD_ERROR"):
        Metrics120Engine.validate_metrics(mock_incompletas)

def test_council_verdict_json_output():
    """Testa se o output do Trading Council segue o contrato exigido pela IA"""
    verdict = CouncilVerdict()
    verdict.all_suggestions = ["Buy Low"]
    verdict.critical_risks = ["High DD"]
    verdict.avg_score = 75.0
    
    output = TradingCouncilEngine.generate_council_input_for_ai(verdict)
    import json
    data = json.loads(output)
    
    assert "insights" in data
    assert "riscos" in data
    assert "oportunidades" in data
    assert "hipoteses_proxima_fase" in data
    assert "score_qualitativo" in data
    assert data["score_qualitativo"] == 75.0

def test_d_plus_1_tracker():
    """Testa se o tracking gera relatorio valido com slippage"""
    tracker = DPlus1Tracker()
    mock_preds = [{"asset": "WIN", "entry_price": 100, "direction": "LONG"}]
    res = tracker.monitor_day("2026-04-25", mock_preds)
    assert "fill_rate_pct" in res
    assert "avg_slippage_pct" in res

def test_diagnostic_agent():
    """Testa criacao de diagnostico"""
    agent = SystemicDiagnosticAgent()
    assert "evolution_decisions.csv" in agent.evidence_csv
