"""
IGTR V14 — Telegram Proxy (REC3 Institutional)
Receptor de Webhooks do Telegram/Make e encaminhamento para o Cockpit Control Plane.
"""
import requests, sys, os

COCKPIT_URL = "http://127.0.0.1:8000/api/v9/inbound"
TOKEN = os.getenv("IGTR_ADMIN_TOKEN", "RECOVERY_TOKEN_V14")

def send_to_cockpit(command, args=None):
    headers = {"Authorization": f"Bearer {TOKEN}"}
    payload = {"command": command, "args": args or {}}
    
    try:
        r = requests.post(COCKPIT_URL, json=payload, headers=headers)
        if r.ok:
            print(f"✅ SUCESSO: Comando {command} entregue ao Cockpit.")
            print(f"Response: {r.json()}")
        else:
            print(f"❌ ERRO: Cockpit recusou comando {command}. Status: {r.status_code}")
            print(f"Detail: {r.text}")
    except Exception as e:
        print(f"❌ ERRO CRÍTICO: Falha na comunicação com Cockpit: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python telegram_proxy.py <COMMAND> <ARGS_JSON>")
        sys.exit(1)
    
    cmd = sys.argv[1].upper()
    args_raw = sys.argv[2] if len(sys.argv) > 2 else "{}"
    import json
    args = json.loads(args_raw)
    
    send_to_cockpit(cmd, args)
