import pytest
import datetime
from unittest.mock import patch
from src.services.ai.ai_orchestrator import AIOrchestrator

@patch("src.services.ai.ai_orchestrator.SovereignDatabaseManager")
def test_ai_circuit_breaker_trip(mock_db):
    """
    Testes provando a funcionalidade do Disjuntor no Orchestrator, 
    onde N falhas consecutivas desarmam as chamadas locais poupando a Nuvem.
    """
    orchestrator = AIOrchestrator()
    
    # Mock forçando falha na chamada interna
    def fail_call(*args, **kwargs):
        raise Exception("429 Too Many Requests Simulated")
        
    orchestrator._call_gemini = fail_call
    orchestrator._call_gpt_fallback = fail_call
    
    # Forçar o erro três vezes
    for _ in range(3):
        # A API fará persist do fallback FAILED
        orchestrator.consult("Force fail prompt", {"phase": "TEST"})
        
    # Na quarta chamada, o circuito deve estar aberto e lançará a exceção interna logo antes
    # que será abafada pelo consult e jogada pro fallback. 
    # Porém, _check_circuit deve acusar CIRCUIT BREAKER OPEN no ValueError gerado 
    # ou lançar o erro na thread (consult captura tudo).
    
    # Ao ser capturado pelo Consult, o Consult engole o erro e faz fallback -> se fallback também falhar = FAILED
    
    assert orchestrator._circuit_open_until is not None, "Circuit_open_until_should_be_set_after_3_fails"
    assert orchestrator._consecutive_failures == 3
    
    # Vamos mockar o __check_circuit manualmente para ver o erro pipocar bruto sem tratamento
    with pytest.raises(Exception, match="CIRCUIT BREAKER OPEN"):
        orchestrator._check_circuit()
