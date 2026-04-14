"""
IGTR - TESTE DE ISOLAMENTO WEBHOOK TELEGRAM (Wave 2.0)
Valida a entrega real via POST JSON simples, sem headers de autenticacao.
"""
import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Carregar variaveis do local institucional
ENV_PATH = "infra/Config/.env"
load_dotenv(dotenv_path=ENV_PATH)

def run_isolated_test():
    webhook_url = os.getenv("MAKE_WEBHOOK_URL")
    if not webhook_url:
        print("[ERRO] MAKE_WEBHOOK_URL nao encontrada no .env.")
        return

    print(f"[IGTR] Iniciando teste de isolamento para: {webhook_url[:35]}...")
    
    payload = {
        "text": f"🏛 *IGTR TESTE MONITOR* ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\nStatus: TESTE DE ISOLAMENTO\nOrigem: src/scripts/test_webhook_isolation.py",
        "timestamp": datetime.now().isoformat(),
        "type": "ISOLATION_TEST"
    }

    test_log = {
        "request": {
            "url": webhook_url,
            "method": "POST",
            "headers": {"Content-Type": "application/json"},
            "payload": payload
        },
        "response": None,
        "status_code": None,
        "timestamp": datetime.now().isoformat()
    }

    try:
        resp = requests.post(
            webhook_url, 
            json=payload, 
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        test_log["status_code"] = resp.status_code
        test_log["response"] = resp.text
        print(f"[OK] Status: {resp.status_code} | Resposta: {resp.text[:100]}")
    except Exception as e:
        test_log["error"] = str(e)
        print(f"[ERRO] Falha no disparo: {e}")

    # Salvar evidencia obrigatoria
    os.makedirs("evidence/telegram", exist_ok=True)
    with open("evidence/telegram/test_runs.json", "w", encoding="utf-8") as f:
        json.dump(test_log, f, indent=4, ensure_ascii=False)
    
    print(f"[EVIDENCIA] Log salvo em evidence/telegram/test_runs.json")
    return test_log

if __name__ == "__main__":
    run_isolated_test()
