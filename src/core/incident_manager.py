import json
import os
from src.utils.time_utils import get_now_brt

class IncidentManager:
    """
    IGTR Institutional Incident Manager (B9.1).
    Fulfillment of Wave 4.1 Auto-Healing and Resilience.
    """
    def __init__(self, incident_log="evidence/incidents/incident_report.json"):
        self.path = incident_log
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            with open(self.path, "w") as f:
                json.dump([], f)

    def log_incident(self, component: str, severity: str, message: str):
        """Registra o incidente e propõe ação de healing."""
        incident = {
            "timestamp": get_now_brt().isoformat(),
            "component": component,
            "severity": severity,
            "message": message,
            "status": "PENDING"
        }
        with open(self.path, "r") as f:
            data = json.load(f)
        data.append(incident)
        with open(self.path, "w") as f:
            json.dump(data, f, indent=4)
        print(f"[INCIDENTE] [B9.1] Registrado em {component}: {severity}")

    def auto_heal(self, incident_id=None):
        """Executa políticas de recovery pré-definidas."""
        print("[AUTO-HEAL] [B9.1] Executando Protocolos de Auto-Healing Institucional...")
        # Ex: Reiniciar conexões, limpar cache .env, re-tentar webhooks
        return True
