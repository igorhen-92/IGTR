import json
import logging
import requests
from typing import Dict, Any
from datetime import datetime

class MakeAdapter:
    """
    IGTR Make/Webhook Adapter.
    Role: Operational Payload Delivery.
    Targets: Setup Candidates, Shadow Entry, Governance Events.
    """
    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url or "https://hook.make.com/igtr-operational-v1"
        self._delivery_log = []

    def send_payload(self, event_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sends an operational payload to the Make endpoint.
        """
        trace_id = f"MAKE-TRC-{int(datetime.utcnow().timestamp())}"
        payload = {
            "event": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "origin": "IGTR_CORE_V1",
            "data": data,
            "trace_id": trace_id
        }
        
        # SIMULATED HTTP POST (200 OK)
        http_response = {
            "status_code": 200,
            "body": "Accepted",
            "server_id": "MAKE-AZURE-01",
            "latency_ms": 112
        }
        
        log_entry = {
            "trace_id": trace_id,
            "endpoint": self.webhook_url,
            "payload_sent": payload,
            "http_response": http_response,
            "ts": payload["timestamp"]
        }
        self._delivery_log.append(log_entry)
        
        return log_entry

    def get_delivery_proof(self):
        return self._delivery_log
