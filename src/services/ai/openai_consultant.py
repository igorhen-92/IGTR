import os
import json
from datetime import datetime
from typing import List, Dict, Any
from openai import OpenAI

class OpenAIConsultant:
    """
    IGTR Institutional AI Audit Layer (B8.1).
    Hardened Version v1.0 - Payload Versioning & Classification.
    """
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.api_key = self.api_key.replace("\n", "").replace("\r", "").strip()
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is mandatory for Hardened Governance.")
            
        self.client = OpenAI(api_key=self.api_key)
        self.audit_log_dir = "evidence/ai_audit"
        self.payload_version = "1.0"
        os.makedirs(self.audit_log_dir, exist_ok=True)

    def _call_audit(self, classification: str, context_ids: dict, prompt: str) -> dict:
        """Chamada centralizada com auditoria rígida."""
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": f"IGTR Institutional Auditor | Class: {classification} | Ver: {self.payload_version}"},
                {"role": "user", "content": prompt}
            ],
            response_format={ "type": "json_object" }
        )
        result = json.loads(response.choices[0].message.content)
        self._log_audit(classification, context_ids, prompt, result)
        return result

    def _log_audit(self, classification: str, ids: dict, req: str, res: dict):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_name = f"AUDIT_{classification}_{ids.get('decision_id', 'NA')}_{timestamp}.json"
        path = os.path.join(self.audit_log_dir, log_name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"ids": ids, "ver": self.payload_version, "req": req, "res": res}, f, indent=4)

    def review_allocation(self, decision_id: str, selection: list) -> dict:
        prompt = f"Identifique correlações e riscos na alocação: {json.dumps(selection)}"
        return self._call_audit("RECOMMENDATION", {"decision_id": decision_id}, prompt)

    def review_daily_allocation(self, decision_id: str, selection: list) -> dict:
        """Compatibilidade para uso no orquestrador"""
        # Hard Audit bypass removed
        result = self.review_allocation(decision_id, selection)
        return result
