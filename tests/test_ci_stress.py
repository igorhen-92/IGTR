import json
import os
import sys
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def run_ci_reviewer(idx: int):
    worker_id = f"worker_{idx}"
    print(f"[{worker_id}] Simulando Pull Request na Pipeline CI/CD...")
    
    # Gerando dados de mock dinâmicos p/ não conflitar hard cache local
    mock_payload = {
        "variant_hash": f"MOCK_CI_STRESS_{idx}",
        "net_profit": 5500.0,
        "expectancy": 210.0,
        "max_drawdown": -1500.0,
        "recovery_factor": 3.7,
        "winrate": 0.65,
        "trades": 80,
        "causal_justification": f"Submissão de Estresse Concorrente. Thread: {worker_id}",
        "stress_context": True
    }
    
    mock_file = f"evidence/mock_stress_{idx}.json"
    os.makedirs("evidence", exist_ok=True)
    with open(mock_file, "w", encoding="utf-8") as f:
        json.dump(mock_payload, f)
        
    start_time = time.time()
    try:
        # Chama a rotina nativa na raiz
        cmd = [sys.executable, "scripts/ci_reviewer_agent.py", mock_file]
        process = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        end_time = time.time()
        
        return {
            "worker_id": worker_id,
            "success": process.returncode == 0 or process.returncode == 1,  # Exit 1 (Veto) is valid for the test rules, Exit 0 is Approv. Returncode > 1 is Crash.
            "returncode": process.returncode,
            "stdout": process.stdout[:200],
            "stderr": process.stderr[:200],
            "duration": end_time - start_time
        }
    except Exception as e:
        return {
            "worker_id": worker_id,
            "success": False,
            "returncode": -1,
            "stdout": str(e),
            "stderr": "",
            "duration": time.time() - start_time
        }
    finally:
        if os.path.exists(mock_file):
            os.remove(mock_file)

def test_concurrent_ci_pipeline():
    print("=========================================================")
    print(" INICIANDO TESTE DE ESTRESSE: AGENT FACTORY (CI/CD)")
    print(" ALVO: 10 Instâncias Concorrentes do ReviewerAgent")
    print("=========================================================")
    
    threads = 10
    results = []
    
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {executor.submit(run_ci_reviewer, i): i for i in range(threads)}
        
        for future in as_completed(futures):
            results.append(future.result())
            
    total_time = time.time() - t0
    
    success_count = sum(1 for r in results if r["success"])
    vetos = sum(1 for r in results if r["returncode"] == 1)
    approvals = sum(1 for r in results if r["returncode"] == 0)
    crashes = sum(1 for r in results if r["returncode"] not in [0, 1])

    print("\n=========================================================")
    print(" RESULTADO DO TESTE DE ESTRESSE")
    print("=========================================================")
    print(f" Tempo Total: {total_time:.2f}s")
    print(f" Sucesso de I/O (Sem Crash Sistêmico): {success_count}/{threads}")
    print(f" LLM Aprovados: {approvals}")
    print(f" LLM Vetados (Exit 1): {vetos}")
    print(f" Crashes HTTP/DB (Exit > 1): {crashes}")
    
    assert crashes == 0, f"Falha de robustez! Houve {crashes} crashes durante a concorrência LLM."
    print("✅ TESTE DE CONCORRÊNCIA CI/CD CONCLUÍDO COM SUCESSO (ZERO CRASHES).")

if __name__ == "__main__":
    test_concurrent_ci_pipeline()
