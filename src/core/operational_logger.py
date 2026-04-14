import json
import os
import time

LOG_PATH = "src/dashboard/data/operational_events.json"

class OperationalLogger:
    @staticmethod
    def log_event(event_type, component, target, rationale, severity="INFO"):
        """
        Materializes an operational systemic decision into a persistent audit trail.
        event_type: "QUARANTINE", "VETO", "EARLY_KILL", "DEGRADATION"
        """
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        
        existing = []
        if os.path.exists(LOG_PATH):
            try:
                with open(LOG_PATH, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except: pass
            
        event = {
            "timestamp": time.time(),
            "event_type": event_type,
            "component": component,
            "severity": severity,
            "target": target,
            "rationale": rationale
        }
        
        existing.append(event)
        
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=4)
