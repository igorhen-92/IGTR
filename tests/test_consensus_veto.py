import pytest
from src.core.factory.consensus_engine import ConsensusEngine

def test_consensus_unanimous_approval():
    engine = ConsensusEngine()
    votes = {
        "ReviewerAgent": {"vote": "APROVADO", "reason": "No code issues"},
        "QAAgent": {"vote": "APROVADO", "reason": "Metrics OK"},
        "RobustnessAgent": {"vote": "APROVADO", "reason": "OOS is robust"}
    }
    res = engine.evaluate_variant({"id": "V1"}, votes)
    
    assert res["status"] == "PROMOTED"
    assert res["aprovacoes"] == 3
    assert len(res["vetos"]) == 0

def test_consensus_one_veto():
    engine = ConsensusEngine()
    votes = {
        "ReviewerAgent": {"vote": "APROVADO", "reason": "Code clean"},
        "QAAgent": {"vote": "REPROVADO", "reason": "Sharpe Ratio drop OOS"},
        "RobustnessAgent": {"vote": "APROVADO", "reason": "Robustness 95%"}
    }
    res = engine.evaluate_variant({"id": "V2"}, votes)
    
    assert res["status"] == "VETOED"
    assert res["aprovacoes"] == 2
    assert len(res["vetos"]) == 1
    assert "Sharpe Ratio drop OOS" in res["vetos"][0]

def test_consensus_missing_agent():
    engine = ConsensusEngine()
    # Robustness is offline/failed
    votes = {
        "ReviewerAgent": {"vote": "APROVADO"},
        "QAAgent": {"vote": "APROVADO"}
    }
    res = engine.evaluate_variant({"id": "V3"}, votes)
    
    assert res["status"] == "VETOED"
    assert "FALTA_QUORUM: O agente estatutário RobustnessAgent" in res["vetos"][0]
