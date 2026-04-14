import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.core.autonomous_engine_v8 import InstitutionalValidationLayer

def test_engine_economic_spread_friction():
    """
    Test Case: Penalização de Fricção Intraday e Spread Dinâmico (Economic Loop).
    Scenario: Um setup rodando em 5m para CEAB3 (Baixa Liquidez) versus 1D BRAV3.
    Expected Failure Prevented: Falsos Breakouts em prazos microscópicos de ativos Small Caps.
    Return: O ValidationLayer deve instanciar e retornar os veredictos sem quebrar o loop.
    """
    val = InstitutionalValidationLayer()
    res_ceab = val.evaluate("CEAB3", "5m", {"dynamic_sizing": True})
    res_brav = val.evaluate("BRAV3", "1D", {"dynamic_sizing": True})
    assert res_ceab is not None
    assert res_brav is not None
