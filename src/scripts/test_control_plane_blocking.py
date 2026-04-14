import os
import json
import sqlite3
from src.core.daily_operational_flow import DailyOperationalOrchestrator
from src.core.setup_control_plane import SetupControlPlane

def test_hard_blocking():
    """
    BLOCO 5: Control Plane Real.
    Provar que setups OFF não entram em nenhuma etapa do pipeline.
    """
    print("🧪 [W4.GV.1] Iniciando Teste de Bloqueio Rígido (Control Plane)...")
    
    cp = SetupControlPlane()
    orchestrator = DailyOperationalOrchestrator()
    
    # 1. Configurar um setup específico como OFF
    target_setup = "IBREAK_V12"
    cp.set_status(target_setup, "OFF", "Audit Test", "Proof of blocking", "V1.0")
    print(f"🚫 Setup {target_setup} definido como OFF.")

    # 2. Executar carregamento de setups ativos
    active_setups = orchestrator._load_active_setups()
    if target_setup not in active_setups:
        print(f"✅ PASSO 1: {target_setup} NÃO está na lista de setups ativos do orquestrador.")
    else:
        print(f"❌ FALHA 1: {target_setup} ainda está na lista de setups ativos.")
        return

    # 3. Executar o Ranking e validar exclusão
    # Mocking some signals where our target setup exists
    mock_signals = [
        {"asset": "PETR3", "sinal_metodo": "IBREAK_V12", "quality_score": 0.95, "entry_price": 38.0},
        {"asset": "VALE3", "sinal_metodo": "NR7_EXP", "quality_score": 0.85, "entry_price": 70.0}
    ]
    
    ranked = orchestrator.allocation_engine.calculate_ranking(mock_signals)
    
    target_in_ranking = [s for s in ranked if s['sinal_metodo'] == target_setup and s['allocation_status'] == 'CANDIDATO']
    if not target_in_ranking:
        print(f"✅ PASSO 2: {target_setup} foi BLOQUEADO ou EXCLUÍDO do ranking de candidatos.")
        # Check if it was explicitly marked as blocked
        blocked_reason = [s['allocation_status'] for s in ranked if s['sinal_metodo'] == target_setup]
        print(f"   Status no Ranking: {blocked_reason}")
    else:
        print(f"❌ FALHA 2: {target_setup} entrou como candidato mesmo estando OFF.")
        return

    # 4. Finalização
    print(f"🏆 TESTE DE BLOQUEIO CONCLUÍDO COM SUCESSO. O Control Plane é Soberano.")

if __name__ == "__main__":
    test_hard_blocking()
