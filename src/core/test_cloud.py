import os
import requests
import sys
from dotenv import load_dotenv

# Carrega chaves do ambiente
load_dotenv()

def test_connectivity():
    print("🛰️ [TESTE CLOUD] Iniciando Prova de Vida IGTR...")
    
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    # Tenta usar a nova variável do usuário ou a antiga
    chat_id = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_CHAT_ID")
    make_url = os.getenv("MAKE_WEBHOOK_URL")

    if not token or not chat_id:
        print(f"❌ Erro: Chaves faltantes. Bot Token: {'OK' if token else '??'}, Chat ID: {'OK' if chat_id else '??'}")
        return

    # 1. Teste Telegram
    print(f"📡 Enviando sinal para o Telegram (ID: {chat_id})...")
    msg = "🚀 IGTR CLOUD: Operação Soberana Ativada e Conectada com Sucesso!"
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    try:
        tg_res = requests.post(url, json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}, timeout=10)
        if tg_res.status_code == 200:
            print("✅ TELEGRAM: Recebido com Sucesso!")
        else:
            print(f"❌ TELEGRAM: Falha (Status {tg_res.status_code}) - Verifique o Token.")
    except Exception as e:
        print(f"❌ TELEGRAM: Erro de conexão: {e}")

    # 2. Teste Make
    if make_url:
        print(f"📡 Enviando sinal para o Make.com...")
        try:
            mk_res = requests.post(make_url, json={"test": "cloud_alive", "message": "IGTR Live"}, timeout=10)
            print(f"✅ MAKE: Status {mk_res.status_code}")
        except:
            print("❌ MAKE: Falha na conexão.")

if __name__ == "__main__":
    test_connectivity()
