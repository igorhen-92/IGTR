import json
import pytest
import os
import sys
from fastapi.testclient import TestClient

# Adicionar a pasta raiz ao sys.path para garantir que os módulos sejam encontrados
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from src.dashboard.app import app

def test_api_lazy_loading_consistency():
    """
    Etapa B3 e B4: Consistência Estrutural Trade-Driven nas Rotas.
    O TestClient extrairá o resumo leve e carregará a matriz separadamente sob lazy load.
    A soma DEVE bater.
    """
    with TestClient(app) as client:
        # 1. Busca os Setups Desacoplados (Endpoint Principal)
        res_setups = client.get("/api/v7/setups")
        assert res_setups.status_code == 200, "Falha de Rota /api/v7/setups"
        
        setups = res_setups.json().get("data", [])
        if not setups: pytest.fail("Setups Base inativos no app.py.")
    
    validations = 0
    divergences = []
    
    for s in setups:
        if not s.get("id", "").startswith("S_"): continue
        
        # O Payload principal NÃO pode vir com os bytes pesados da Array!
        assert "trades_list" not in s, f"VETO ARQUITETURAL: Payload da UI falhou na segurança e mandou {s['id']} Trades no Index!"
        assert s.get("has_trades_physical") == True, f"Falsa aprovação de physical data em {s['id']}"
        
        # 2. Lazy Load: Buscando Trades Analiticos na Rota Especifica
        res_trades = client.get(f"/api/v7/setups/{s['id']}/trades?skip=0&limit=99999")
        assert res_trades.status_code == 200, f"Rota {s['id']}/trades inativa"
        
        lazy_data = res_trades.json()
        trades = lazy_data.get("data", [])
        assert len(trades) > 0, "Lazy Load não retornou array válido."
        
        # B4: Prova de Consistência (Cálculo Manual vs Endpoint)
        real_pnl = round(sum(t.get("pnl_brl", 0.0) for t in trades), 2)
        reported_pnl = round(s.get("net_profit_brl", 0.0), 2)
        
        if abs(real_pnl - reported_pnl) > 0.05:
            divergences.append(f"[{s['id']}] ERRO CRÍTICO NA ROTA: Sincronismo {real_pnl} físico != {reported_pnl} reportado.")
            
        validations += 1
        
    assert len(divergences) == 0, "\\n".join(divergences)
    assert validations > 0

if __name__ == "__main__":
    print("==================================================")
    print("🚀 AUDIT SUITE V16.0 - ENDPOINT CONSISTENCY")
    print("==================================================")
    
    try:
        from src.dashboard.app import APP_STATE
        APP_STATE["status"] = "OK"  # Forçar mock passivo no status para testes se nao tiver preloader async concluido
        
        test_api_lazy_loading_consistency()
        print("✅ MÓDULO 4: Rotas de Arquitetura Fragmentada validadas (B3, B4).")
        print("✅ PROVA: Payload vazio no index (MBytes salvos) e Lazy Load somando estritamente os lucros sem desvios.")
        
        print("\\n📈 COBERTURA: O Sistema escalou sem quebrar a Verdade dos Dados.")
    except AssertionError as e:
        print(f"\\n❌ VETO - DOM PROTECTIONS FAILED / MATH CORRUPT\\n{str(e)}")
        sys.exit(1)
