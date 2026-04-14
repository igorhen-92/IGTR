import os
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional

GOVERNANCE_LOG = "src/dashboard/data/governance_log.json"

class GovernanceEngine:
    """
    IGTR Governance Control Plane (V13.6).
    Responsible for persistent tracking of Change Requests, Approvals, and Promotions.
    Independent of IA Runtime.
    """
    
    @staticmethod
    def _load_log() -> List[Dict[str, Any]]:
        if os.path.exists(GOVERNANCE_LOG):
            try:
                with open(GOVERNANCE_LOG, "r", encoding="utf-8") as f:
                    return json.load(f)
            except: return []
        return []

    @staticmethod
    def _save_log(data: List[Dict[str, Any]]):
        os.makedirs(os.path.dirname(GOVERNANCE_LOG), exist_ok=True)
        with open(GOVERNANCE_LOG, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    @classmethod
    def create_change_request(cls, requester: str, component: str, description: str, impact: str) -> str:
        log = cls._load_log()
        cr_id = f"CR-{int(time.time())}"
        entry = {
            "type": "CHANGE_REQUEST",
            "id": cr_id,
            "timestamp": datetime.now().isoformat(),
            "requester": requester,
            "component": component,
            "description": description,
            "impact": impact,
            "status": "PENDING_REVIEW",
            "reviews": [],
            "approval_status": "NONE"
        }
        log.append(entry)
        cls._save_log(log)
        print(f"✅ [GOVERNANCE] Change Request {cr_id} criado para {component}.")
        return cr_id

    @classmethod
    def submit_review(cls, cr_id: str, reviewer: str, verdict: str, comments: str):
        log = cls._load_log()
        for entry in log:
            if entry.get("id") == cr_id:
                entry["reviews"].append({
                    "reviewer": reviewer,
                    "timestamp": datetime.now().isoformat(),
                    "verdict": verdict,
                    "comments": comments
                })
                cls._save_log(log)
                print(f"📝 [GOVERNANCE] Review submetido para {cr_id} por {reviewer}: {verdict}")
                return
        raise ValueError(f"CR ID {cr_id} não encontrado.")

    @classmethod
    def approve_action(cls, cr_id: str, approver: str, rationale: str):
        log = cls._load_log()
        for entry in log:
            if entry.get("id") == cr_id:
                # Rule: At least one positive review required (Simplified for proof)
                if not any(r["verdict"] == "APPROVED" for r in entry["reviews"]):
                     print(f"❌ [GOVERNANCE] Falha na aprovação de {cr_id}: Sem reviews favoráveis.")
                     return
                
                entry["status"] = "APPROVED"
                entry["approval_status"] = "FINAL_APPROVAL"
                entry["approver"] = approver
                entry["approval_timestamp"] = datetime.now().isoformat()
                entry["rationale"] = rationale
                cls._save_log(log)
                print(f"⚖️ [GOVERNANCE] {cr_id} APROVADO por {approver}.")
                return
        raise ValueError(f"CR ID {cr_id} não encontrado.")

    @classmethod
    def log_promotion(cls, cr_id: str, from_env: str, to_env: str, operator: str):
        log = cls._load_log()
        # Verification Gate
        cr = next((e for e in log if e["id"] == cr_id), None)
        if not cr or cr["approval_status"] != "FINAL_APPROVAL":
            print(f"⚠️ [SECURITY VETO] Promoção bloqueada. CR {cr_id} não possui aprovação final.")
            return False

        entry = {
            "type": "PROMOTION_EVENT",
            "cr_id": cr_id,
            "timestamp": datetime.now().isoformat(),
            "from": from_env,
            "to": to_env,
            "operator": operator,
            "status": "SUCCESS"
        }
        log.append(entry)
        cls._save_log(log)
        print(f"🚀 [ENV] Promoção {from_env} -> {to_env} registrada para {cr_id}.")
        return True

if __name__ == "__main__":
    # Teste de Runtime Soberano
    engine = GovernanceEngine()
    cid = engine.create_change_request("DevDirector", "PoliticaRiscoPro", "Ajuste de Spread Filter para 12 pts", "MEDIUM")
    engine.submit_review(cid, "StatDirector", "APPROVED", "Métricas de stress suportam o ajuste.")
    engine.approve_action(cid, "CouncilBoard", "Homologado conforme stress test V13.6")
    engine.log_promotion(cid, "HML", "PROD", "SystemOrchestrator")
