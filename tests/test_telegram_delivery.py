import sys
import unittest.mock
from src.core.daily_operational_flow import DailyOperationalOrchestrator
from dotenv import load_dotenv
load_dotenv()

@unittest.mock.patch("src.core.daily_operational_flow.requests.post")
def test_telegram_layout(mock_post):
    # Configura o mock para simular sucesso (HTTP 200)
    mock_post.return_value.status_code = 200
    mock_post.return_value.text = "OK"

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
        print("MENSAGEM MONTADA (MOCKADA):")
        print("--------------------")
        print(msg)
        print("--------------------")
        
        delivery_log = []
        success = orch._send_telegram(msg, delivery_log, "B3SA3")
        
        print("\nResultado do Webhook (MOCKADO):")
        print(f"Sucesso: {success}")
        print(f"Log de Delivery: {delivery_log}")
        
        # Opcional: validar que a chamada externa realmente tentou ser feita pelo orquestrador
        assert mock_post.called, "requests.post não foi chamado, a arquitetura do delivery falhou!"
        
    except Exception as e:
        print(f"Erro no envio: {e}")

if __name__ == '__main__':
    test_telegram_layout()
