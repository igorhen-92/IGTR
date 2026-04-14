import os
import sys
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.core.autonomous_directorate import AgentAlpha, AgentRisk

def test_regression_against_golden_baseline():
    """
    Test Case: Módulo de Regression Testing Baseline.
    Scenario: Injetar inputs mockativos antigos e garantir que a aprovação matemática base não mudou.
    Expected Failure Prevented: Corrupção do core matemático que altere julgamentos do passado (Regression Bug).
    Return: As responses do Alpha e Risk Agents devem bater flag a flag com v8_3_golden_baseline.json.
    """
    baseline_path = os.path.join(os.path.dirname(__file__), "fixtures", "v8_3_golden_baseline.json")
    with open(baseline_path, "r") as f:
        golden = json.load(f)
        
    # Mock Run Setup B
    agentA = AgentAlpha()
    # (setup B fragile)
    frag_metr = {"oos_profit": 3500, "sideways_drag": 0.9, "rw_stability": [2.0, 0.1, 1.8]}
    resA = agentA.evaluate(frag_metr, {})
    
    assert golden["expected_outputs"]["setup_B_fragile"]["vetoed"] == ("FRAGILE_EDGE_VARIANCE" in resA["flags"]), "Regression Alert: Setup B fragile output diverged"

    # Mock Run Setup C
    agentR = AgentRisk()
    metr = {"oos_profit": 1000, "oos_dd": -3000, "crash_dd": -1500}
    resR = agentR.evaluate(metr, {})
    
    assert resR["veto"] == golden["expected_outputs"]["setup_C_risk"]["vetoed"], "Regression Alert: Setup C risk output diverged"
