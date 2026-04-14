import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.core.background_orchestrator import BackgroundOrchestrator
from src.core.autonomous_engine_v8 import InstitutionalValidationLayer
from src.core.autonomous_directorate import DirectorateBoard

def test_smoke_e2e_pipeline():
    """
    Test Case: End-to-End Smoke Test.
    Scenario: Forçar Payload cruzar Block 5 -> Block 7 -> Block 4 sem quebrar conectores.
    Expected Failure Prevented: Bugs de Pipe I/O (Variáveis desencontradas entre os módulos principais).
    Return: Complete traversal successfully returning evaluation tuple.
    """
    orc = BackgroundOrchestrator()
    asset, tf = orc.select_next_target()
    
    val = InstitutionalValidationLayer()
    engine_res = val.evaluate(asset, tf, {"dynamic_sizing": True})
    
    assert engine_res is not None, "Smoke E2E: Engine failed to produce output"
    
    directorate = DirectorateBoard()
    dir_res = directorate.evaluate_setup(f"{asset}_{tf}_SMOKE", engine_res, {})
    
    assert "vetoed" in dir_res["final_verdict"], "Smoke E2E: Directorate failed to attach veto schema"
