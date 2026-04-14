import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.core.autonomous_directorate import AgentAlpha

def test_alpha_variance_filter():
    """
    Test Case: detecção de métricas frágeis (Variance Filter).
    Scenario: OOS Profit existe, mas rw_stability (Rolling Window) possui alta variância (desvio > 1.0).
    Expected Failure Prevented: Aprovação de setup que engana no PnL global mas balança no intraday (Curve Fitting passivo).
    Return: Deve conter a flag 'FRAGILE_EDGE_VARIANCE' e score reduzido.
    """
    agent = AgentAlpha()
    fragile_metrics = {"oos_profit": 3500, "sideways_drag": 0.9, "rw_stability": [2.0, 0.1, 1.8]}
    res = agent.evaluate(fragile_metrics, {})
    assert "FRAGILE_EDGE_VARIANCE" in res["flags"], "Failed to detect fragile variance"
