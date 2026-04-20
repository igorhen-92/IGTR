import requests
import json
import os
import uuid
import time
from datetime import datetime

class WebhookManager:
    """Epic 7.1/Etapa 18: Outbound Signaling & Alerting via Make.com. Fluxo Bi-direcional."""
    
    MAKE_URL = os.getenv("IGTR_MAKE_URL", "https://hook.us1.make.com/placeholder-igtr-v9")
    PERSISTENCE_DB = "src/dashboard/data/directorate_decisions.json"
    AUDIT_LOG = "src/dashboard/data/webhook_audit.log"
    
    @classmethod
    def send_signal(cls, setup_id: str, action: str, price: float, asset: str):
        payload = {
            "msg_id": str(uuid.uuid4()),
            "type": "OPERATIONAL_SIGNAL",
            "timestamp": datetime.now().isoformat(),
            "data": {
                "setup_id": setup_id,
                "asset": asset,
                "action": action,
                "price": price,
                "msg": f"🚀 IGTR SIGNAL: {action} {asset} @ {price}"
            }
        }
        return cls._post_to_make(payload)

    @classmethod
    def send_critical_alert(cls, message: str, node: str = "ENGINE_CORE"):
        payload = {
            "msg_id": str(uuid.uuid4()),
            "type": "CRITICAL_ALERT",
            "timestamp": datetime.now().isoformat(),
            "data": {
                "node": node,
                "message": message,
                "severity": "CRITICAL"
            }
        }
        return cls._post_to_make(payload)
        
    @classmethod
    def send_dplus1_briefing(cls, message: str):
        payload = {
            "msg_id": str(uuid.uuid4()),
            "type": "DPLUS1_REVIEW",
            "timestamp": datetime.now().isoformat(),
            "data": {
                "node": "D1_ENGINE",
                "message": message,
                "severity": "INFO"
            }
        }
        return cls._post_to_make(payload)
        
    @classmethod
    def request_council_approval(cls, setup_data: dict):
        """Etapa 18: Handshake Bi-direcional com Conselho (Telegram)"""
        req_id = str(uuid.uuid4())
        payload = {
            "msg_id": req_id,
            "type": "COUNCIL_APPROVAL_REQUEST",
            "timestamp": datetime.now().isoformat(),
            "data": {
                "setup_id": setup_data.get("id"),
                "net_profit": setup_data.get("net_profit_brl"),
                "winrate": setup_data.get("winrate_pct"),
                "drawdown": setup_data.get("max_dd_brl")
            }
        }
        
    @classmethod
    def _log_audit(cls, payload: dict, success: bool, status_code: int = 0):
        os.makedirs(os.path.dirname(cls.AUDIT_LOG), exist_ok=True)
        with open(cls.AUDIT_LOG, "a", encoding="utf-8") as f:
            ts = datetime.now().isoformat()
            status = "✅ SUCCESS" if success else f"❌ FAILED ({status_code})"
            f.write(f"[{ts}] {status} | Type: {payload['type']} | ID: {payload['msg_id']}\n")

    @classmethod
    def _post_to_make(cls, payload: dict, retries=3):
        """Etapa 18: Retries e Fallback de Rede."""
        attempt = 0
        while attempt < retries:
            try:
                print(f"📡 [WEBHOOK] Enviando {payload['type']} para Make (Attempt {attempt+1})...")
                
                # Tratamento local (simulador logico para ambiente dev)
                if "placeholder" in cls.MAKE_URL:
                    print("   ⚠️ Webhook de placeholder rodando. Simulação de rede (Mock Network 200).")
                    return True
                    
                response = requests.post(cls.MAKE_URL, json=payload, timeout=5)
                if response.status_code in [200, 201]:
                    print("   ✅ Entregue.")
                    cls._log_audit(payload, True, response.status_code)
                    return True
                else:
                    print(f"   ❌ Falha Delivery ({response.status_code}).")
                    cls._log_audit(payload, False, response.status_code)
            except Exception as e:
                print(f"   ❌ Network Error: {e}")
            
            attempt += 1
            if attempt < retries: time.sleep(2)
            
        print("   🚨 FALHA DEFINITIVA APÓS MAX RETRIES.")
        cls._log_audit(payload, False, 500)
        return False
        
    @classmethod
    def _persist_interaction(cls, req_id: str, payload: dict, delivered: bool, status: str):
        """Etapa 18: Fluxo Persistido de Ida e Volta p/ Tracking IGTR -> Telegram"""
        os.makedirs(os.path.dirname(cls.PERSISTENCE_DB), exist_ok=True)
        db = []
        if os.path.exists(cls.PERSISTENCE_DB):
            try:
                with open(cls.PERSISTENCE_DB, "r", encoding="utf-8") as f:
                    db = json.load(f)
            except: pass
            
        interaction = {
            "interaction_id": req_id,
            "last_updated": datetime.now().isoformat(),
            "delivered_to_make": delivered,
            "telegram_status": status,
            "outbound_payload": payload,
            "inbound_reply": None
        }
        db.append(interaction)
        
        with open(cls.PERSISTENCE_DB, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=4)
            
    @classmethod
    def simulate_telegram_inbound_reply(cls, req_id: str, action: str, member: str):
        """Handler endpoint para quando o Make.com mandar o POST de volta do Telegram."""
        if not os.path.exists(cls.PERSISTENCE_DB): return False
        
        with open(cls.PERSISTENCE_DB, "r", encoding="utf-8") as f:
            db = json.load(f)
            
        found = False
        for i in db:
            if i.get("interaction_id") == req_id:
                i["telegram_status"] = "REPLIED"
                i["last_updated"] = datetime.now().isoformat()
                i["inbound_reply"] = {
                    "action": action, # APPROVED ou REJECTED
                    "council_member": member,
                    "timestamp": datetime.now().isoformat()
                }
                found = True
                break
                
        if found:
            with open(cls.PERSISTENCE_DB, "w", encoding="utf-8") as f:
                json.dump(db, f, indent=4)
            print(f"✅ INBOUND WEBHOOK Make->IGTR processado: Veredito {action} do conselheiro {member}.")
        return found

if __name__ == "__main__":
    test_setup = {"id": "S_TEST_TELEGRAM_1", "net_profit_brl": 45000, "winrate_pct": 55.4, "max_dd_brl": -3200}
    # Envia e Persiste
    req_id = WebhookManager.request_council_approval(test_setup)
    # Simula resposta do Telegram 2 segundos depois (Make chamaria via FastAPI POST)
    time.sleep(1)
    WebhookManager.simulate_telegram_inbound_reply(req_id, "APPROVED_WITH_RESSALVA", "@igor_director")
