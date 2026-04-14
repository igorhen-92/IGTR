import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.core.background_orchestrator import BackgroundOrchestrator

def test_orchestrator_quarantine_logic():
    """
    Test Case: Repulsão de Barren Ground (Quarantine Logic).
    Scenario: A base de conhecimento possui 20 falhas seguidas no eixo CEAB3-15m.
    Expected Failure Prevented: O robô ficar preso infinitamente tentando achar Alpha num cluster morto.
    Return: select_next_target() NÃO deve retornar CEAB3-15m como prioridade Top 1.
    """
    orc = BackgroundOrchestrator()
    orc.knowledge = {
        f"hash{i}": {"asset": "CEAB3", "tf": "15m", "approved": False} for i in range(20)
    }
    asset, tf = orc.select_next_target()
    assert not (asset == "CEAB3" and tf == "15m"), "Orchestrator selected quarantined barren ground!"
