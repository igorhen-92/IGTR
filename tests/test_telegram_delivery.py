import sys
from src.core.daily_operational_flow import DailyOperationalOrchestrator
from dotenv import load_dotenv
load_dotenv()

def test_telegram_layout():
    print("Iniciando Teste Local de Transmissao de Mensageria (Redesign Institucional V4)...")
    
    orch = DailyOperationalOrchestrator()
    
    # Fake evolution payload matching new layout extraction
    simulated_payload = [{
        "asset": "B3SA3",
        "setup_id": "STP-TREND-01",
        "variant_id": "VAR-IA-04",
        "regime": "BEARISH VIX.ALTO",
        "justificativa": "Resiliente em baixa, IA aprova expansão de alvo.",
        "entry_price": 10.50,
        "stop_price": 10.00,
        "target_price": 12.00,
        "politica_risco_pro": "Fallback caso nulo"
    }]
    
    try:
        # Override decision_id to avoid false collision
        orch.decision_id = "AUDIT-HARD-REALITY"
        
        # We manually build the message and send
        msg = orch._build_trade_msg(simulated_payload[0])
        print("MENSAGEM MONTADA:")
        print("--------------------")
        print(msg)
        print("--------------------")
        
        delivery_log = []
        success = orch._send_telegram(msg, delivery_log, "B3SA3")
        
        print("\nResultado do Webhook:")
        print(f"Sucesso: {success}")
        print(f"Log de Delivery: {delivery_log}")
        
    except Exception as e:
        print(f"Erro no envio: {e}")

if __name__ == '__main__':
    test_telegram_layout()
