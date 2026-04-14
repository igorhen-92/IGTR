import json
import os
import time

OUTB_LOG = os.path.join(os.path.dirname(__file__), "..", "dashboard", "data", "telegram_out_logs.json")
LEDGER = os.path.join(os.path.dirname(__file__), "..", "dashboard", "data", "real_world_interactions_ledger.json")

class HumanFeedbackLoop:
    """Epic 7: Feedback Loop Humano Telemetrado."""
    
    @staticmethod
    def register_push_sent(genotype_id):
        # 7.1 Tracking de Alertas
        os.makedirs(os.path.dirname(OUTB_LOG), exist_ok=True)
        logs = []
        if os.path.exists(OUTB_LOG):
            with open(OUTB_LOG, "r") as f: logs = json.load(f)
        logs.append({"genotype_id": genotype_id, "timestamp": time.time(), "status": "PENDING_HUMAN"})
        with open(OUTB_LOG, "w") as f: json.dump(logs, f, indent=4)
        print(f"📡 [PUSH SENT] Alert tracked for {genotype_id}.")

    @staticmethod
    def receive_webhook(genotype_id, asset, tf, action, pnl_real=None):
        # 7.2 Tracking de Ação Humana & 7.3 Reconciliation
        print(f"👤 [HUMAN_ACTION_CATCHED] {action} for Setup {genotype_id}")
        
        # 7.4 Persistência Em Ledger Imutável
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        ledger = []
        if os.path.exists(LEDGER):
            with open(LEDGER, "r") as f: ledger = json.load(f)
            
        ledger.append({
            "genotype_id": genotype_id,
            "asset": asset,
            "tf": tf,
            "action": action, # e.g., "IGNORED", "TRADED", "REJECTED"
            "pnl_reconciled": pnl_real,
            "timestamp": time.time()
        })
        with open(LEDGER, "w") as f: json.dump(ledger, f, indent=4)
        return {"status": "success", "ledgers_updated": True}
        
if __name__ == "__main__":
    HumanFeedbackLoop.register_push_sent("V8-999")
    HumanFeedbackLoop.receive_webhook("V8-999", "CEAB3", "15m", "IGNORED")
