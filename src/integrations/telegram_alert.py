import json
import urllib.request
import os
from datetime import datetime

# IGTR Real Integration Pipeline (No Skeletons)
# For local Sovereign test, prints JSON payload exactly as it goes over the wire

# The user can inject real webhooks here later without AI
MAKE_WEBHOOK = os.getenv("IGTR_TELEGRAM_WEBHOOK", "http://localhost:8000/api/mock_telegram")

def send_daily_shadow_alert(setups_data, execution_date):
    """
    Triggers a webhook via Make (Integromat) sending the Top 5 OOS execution results.
    """
    sorted_s = sorted(setups_data, key=lambda x: x.get("multi_metric_score", 0), reverse=True)
    top_overall = sorted_s[:3]
    
    msg_lines = [
        f"🤖 *IGTR SOVEREIGN - RESUMO D-1 ({execution_date})*",
        f"Base consolidada: {len(setups_data)} setups ativos.",
        f"",
        f"🏆 *TOP 3 INSTITUCIONAL*",
    ]
    
    for rank, s in enumerate(top_overall, 1):
        lot = s.get('sizing_analysis', {}).get('lot_size', 'N/A')
        cap = s.get('sizing_analysis', {}).get('capital_allocated_brl', 'N/A')
        msg_lines.append(f"{rank}. {s['id']} ({s['asset']} {s['timeframe']}) | Lote: {lot} (R$ {cap})")
        
    payload = {
        "text": "\n".join(msg_lines),
        "parse_mode": "Markdown",
        "action": "igtr_daily_shadow_report"
    }
    
    req = urllib.request.Request(
        MAKE_WEBHOOK,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    
    try:
        urllib.request.urlopen(req, timeout=5)
        print("✅ [TELEGRAM] Alerta via Webhook enviado com sucesso.")
    except Exception as e:
        print(f"⚠️ [TELEGRAM/MAKE] Webhook não disponível localmente: {e}")
        print("--- Payload de Execução ---")
        print(payload["text"])
        print("---------------------------")
        
if __name__ == "__main__":
    DATA_HML = "src/dashboard/data/hml/setups_prod.json"
    if os.path.exists(DATA_HML):
        with open(DATA_HML, "r", encoding="utf-8") as f:
            data = json.load(f)
            send_daily_shadow_alert(data, datetime.now().strftime("%Y-%m-%d"))
