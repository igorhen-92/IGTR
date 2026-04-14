import os
import json
from datetime import datetime
from src.core.env_manager import EnvManager

class AuditLogger:
    """Epic 8.3: Institutional Command & Action Traceability."""
    
    AUDIT_FILE = os.path.join(EnvManager.LOGS_PATH, "institutional_audit.jsonl")
    
    @classmethod
    def log_command(cls, user: str, role: str, command: str, args: dict, status: str):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user": user,
            "role": role,
            "command": command,
            "args": args,
            "status": status,
            "env": EnvManager.ENV_MODE
        }
        
        os.makedirs(os.path.dirname(cls.AUDIT_FILE), exist_ok=True)
        try:
            with open(cls.AUDIT_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
            return True
        except Exception as e:
            print(f"❌ Error writing to Audit Log: {e}")
            return False

    @classmethod
    def get_recent_logs(cls, limit: int = 50):
        if not os.path.exists(cls.AUDIT_FILE):
            return []
        
        logs = []
        try:
            with open(cls.AUDIT_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    logs.append(json.loads(line))
            return logs[-limit:]
        except:
            return []
