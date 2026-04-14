import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.core.autonomous_directorate import AgentRisk

def test_risk_sharpe_proxy_veto():
    """
    Test Case: Bloqueio estrito de assimetria de Risco (Sharpe Proxy < 0.5).
    Scenario: OOS Profit é 1000, mas Max Drawdown OOS é -3000. Retorno/Risco = 0.33.
    Expected Failure Prevented: Sobrevivência de setups P0.5 que perdem 3x mais do que ganham em janelas de stress.
    Return: VETO absoluto (veto=True) e flag 'POOR_RISK_REWARD'.
    """
    agent = AgentRisk()
    metrics = {"oos_profit": 1000, "oos_dd": -3000, "crash_dd": -1500}
    res = agent.evaluate(metrics, {})
    assert res["veto"] is True, "Failed to veto poor Risk/Reward (Sharpe proxy < 0.5)"
    assert "POOR_RISK_REWARD" in res["flags"]
