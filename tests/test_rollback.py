import time
import os
import sys

# Setup for local imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from src.core.release_manager import ReleaseManager

def test_rollback_speed_and_integrity():
    rm = ReleaseManager()
    print("=== TESTE INSTITUCIONAL DE ROLLBACK & PROMOTE (SPRINT ALFA) ===")
    
    # Ensure a dummy dashboard exists if missing
    if not os.path.exists(rm.dash_file):
        with open(rm.dash_file, 'w') as f: f.write("<html><body>BASELINE INITIAL</body></html>")
            
    # 1. Snapshot as Candidate
    print("[1] Registrando Snapshot Candidato...")
    res = rm.create_snapshot(version_name="FEATURE-CANDIDATE-X")
    assert res["status"] == "OK"
    candidate_hash = res["snapshot"]["hash"]
    
    status = rm.get_status()
    assert status["candidate_hash"] == candidate_hash
    print(f"  -> Snapshot criado com hash candidato: {candidate_hash}")

    # 2. Promote to Baseline
    print(f"[2] Promovendo {candidate_hash} a Baseline Oficial...")
    rm.promote(candidate_hash)
    status = rm.get_status()
    assert status["stable_baseline"] == candidate_hash
    print("  -> Promoção confirmada! (Baseline Viva)")

    # 3. Test Freeze Module
    print("[3] Congelando modulo Setup Viewer...")
    rm.freeze_module("setup_viewer")
    status = rm.get_status()
    assert status["modules_status"]["setup_viewer"] == "FROZEN"
    print("  -> Modulo travado com sucesso.")

    # 4. Corrompemos a Ui (Simulando um release ruim após promoção)
    print(f"[4] Simulando quebra na UI pelo Cockpit...")
    with open(rm.dash_file, 'w') as f: 
        f.write("<html><script>CRASH_REACT_DOM()</script></html>")
        
    status = rm.get_status()
    assert status["is_drifted"] == True
    print("  -> UI Drift fático detectado. Base corrompida. (Drift Ativo)")

    # 5. Rollback Mecânico
    print(f"[5] Acionando BOTÃO FALLBACK FORÇADO para baseline ativa ({candidate_hash})...")
    res_restore = rm.restore_baseline(candidate_hash)
    
    assert res_restore["status"] == "OK"
    assert "time_taken_ms" in res_restore
    
    duration_ms = res_restore["time_taken_ms"]
    print(f"  -> Rollback mecânico executado em {duration_ms:.2f} ms")
    assert duration_ms < 1000, "VIOLAÇÃO: Restore físico não atendeu latência O(1)"
    
    status = rm.get_status()
    assert status["is_drifted"] == False
    
    # Validar restauração
    with open(rm.dash_file, 'r', encoding='utf-8') as f:
        reco = f.read()
    assert "CRASH_REACT_DOM" not in reco
    
    print("\n[SUCESSO] Sprint Alfa Hard Gate Validado: Snapshot Candidato, Promote Seguro, Freeze Tracking e Rollback Físico executados estritamente.")

if __name__ == "__main__":
    test_rollback_speed_and_integrity()
