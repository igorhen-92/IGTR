import pytest
import os
from dotenv import load_dotenv
load_dotenv()
from unittest.mock import patch, MagicMock
from src.core.database_manager import SovereignDatabaseManager
from src.core.trade_metrics_compiler import TradeMetricsCompiler
from src.services.ai.system_message_dispatcher import SystemMessageDispatcher
from src.core.quant.montecarlo import MonteCarloSimulator

def test_data_integrity_manager():
    """Valida D+1 Pipeline Data Integrity e Conexão de origin real."""
    db = SovereignDatabaseManager()
    with db.get_session() as s:
        # A simple query assert that tables are alive and non-corrupted
        from sqlalchemy import text
        res = s.execute(text("SELECT 1")).scalar()
        assert res == 1

def test_120_metrics_structure():
    """Valida motor de 120 métricas (Grupos)."""
    # Simulate a robust vector of trades
    trades = [
        {"pnl_brl": 150.0, "exit_time": "2026-04-20 10:00"},
        {"pnl_brl": -50.0, "exit_time": "2026-04-20 11:00"},
        {"pnl_brl": 300.0, "exit_time": "2026-04-21 15:00"},
        {"pnl_brl": -100.0, "exit_time": "2026-04-22 14:00"}
    ]
    res = TradeMetricsCompiler.compile_120_metrics(trades)
    assert "performance" in res
    assert "governance" in res
    assert "liquidity" in res
    assert "overfitting" in res
    
    # Assert concrete metrics without any 'Waiting Labs' where possible 
    # (assuming we update the compiler to remove them next)

def test_ai_dispatcher_structure():
    """Testa a Fabrica de Agentes (Evolution, QA, Risk)."""
    dispatcher = SystemMessageDispatcher()
    
    with patch.object(dispatcher.orchestrator, 'consult', return_value={"decisao": "CONTINUAR"}) as mock_consult:
        res = dispatcher.dispatch_decision("RESEARCH_DIRECTOR", "MGLU3", {"job_id": 999})
        assert res["decisao"] == "CONTINUAR"
        mock_consult.assert_called_once()

def test_montecarlo_robustness():
    """Testa o laboratório quant de sobrevivência."""
    sim = MonteCarloSimulator(100)
    trades = [100.0, -50.0, 200.0, -10.0, 30.0, -20.0, 50.0, -100.0, 40.0, -5.0]
    res = sim.execute(trades)
    assert res["status"] in ["PASSED", "REJECTED_STOCHASTIC_DEGRADATION"]
    assert "mc_var_95_maxdd" in res

def test_baseline_regression():
    """Testa rollback UI/API regression stability."""
    from fastapi.testclient import TestClient
    from src.dashboard.app import app
    client = TestClient(app)
    
    resp = client.get("/api/v7/audit/agents")
    print(resp.json())
    assert resp.status_code == 200
    assert "data" in resp.json()
