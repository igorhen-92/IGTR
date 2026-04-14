import requests
import json
import os

# CONFIGURAÇÃO DE SEGURANÇA INSTITUCIONAL
TELEGRAM_WEBHOOK = os.getenv("IGTR_MAKE_TELEGRAM_WEBHOOK", "https://hook.make.com/example")

def send_institutional_alert(message):
    """
    Envia alertas críticos para o canal da Diretoria.
    """
    payload = {
        "timestamp": os.popen("date /t").read().strip(),
        "type": "INSTITUTIONAL_ALERT",
        "message": message,
        "priority": "P0"
    }
    try:
        # requests.post(TELEGRAM_WEBHOOK, json=payload)
        print(f"📡 [MOCK SEND] Alerta enviado para Telegram: {message}")
    except Exception as e:
        print(f"❌ Falha no envio Telegram: {e}")

def broadcast_top5_ranking(setups):
    """
    Formata e envia o TOP 5 por Ativo+TF.
    """
    msg = "🏛️ IGTR BOARD: TOP 5 ELITE RANKING\n\n"
    # Lógica de agrupamento simplificada para o alerta
    for s in setups[:5]:
        msg += f"🔹 {s['id']} ({s['asset']}/{s['timeframe']}): Score {s['multi_metric_score']} | Mensal: R$ {s['monthly_profit_avg_brl']}\n"
    
    send_institutional_alert(msg)

if __name__ == "__main__":
    # Carregar base auditada
    with open("src/dashboard/data/prod/setups_prod.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Ordenar por Score
    data.sort(key=lambda x: x.get("multi_metric_score", 0), reverse=True)
    broadcast_top5_ranking(data)
