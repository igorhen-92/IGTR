import time
import requests
import subprocess
import os
import signal
from src.core.webhook_manager import WebhookManager
from src.core.env_manager import EnvManager

class IGTRWatchdog:
    """Epic 8.1: 24/7 Resilience Guard & Auto-Recovery."""
    
    API_URL = "http://127.0.0.1:8000/api/health"
    CHECK_INTERVAL = 30  # segundos
    FAILURE_THRESHOLD = 3
    ENGINE_SCRIPT = "src/core/autonomous_engine_v8.py"
    
    def __init__(self):
        self.failure_count = 0
        self.server_process = None
        self.engine_process = None

    def check_health(self):
        try:
            res = requests.get(self.API_URL, timeout=5)
            if res.status_code == 200:
                data = res.json()
                if data.get("status") == "DATA_PIPELINE_OK":
                    return True
                else:
                    print(f"⚠️ Watchdog: Pipeline degraded ({data.get('status')})")
            return False
        except Exception as e:
            print(f"⚠️ Watchdog: API Unreachable ({e})")
            return False

    def recover(self):
        print("🚨 Watchdog: Falha Crítica ou Motor Offline detectado. Iniciando Auto-Recovery...")
        WebhookManager.send_critical_alert("Auto-Recovery Iniciado: API Fora do Ar ou Degradada.", node="WATCHDOG")
        
        # Kill e Restart via boot (Simulado: em prod o sovereign_boot.py faria o restart)
        # Para este script autonômo, tentamos subir o motor se estiver morto
        if not self.engine_process or self.engine_process.poll() is not None:
             print("🚀 Watchdog: Reiniciando Motor de Sinais (Engine V8)...")
             self.engine_process = subprocess.Popen([sys.executable, self.ENGINE_SCRIPT])
        
        self.failure_count = 0
        WebhookManager.send_critical_alert("Auto-Recovery Concluído: Motor Reiniciado.", node="WATCHDOG")

    def run(self):
        import sys
        print(f"🛡️ IGTR Sovereign Watchdog V18.0 ativo. Monitorando Dashboard e Engine 24/7...")
        while True:
            if self.check_health():
                if self.failure_count > 0:
                    print("✅ Watchdog: Health Restored.")
                self.failure_count = 0
            else:
                self.failure_count += 1
                print(f"❌ Watchdog: Failure {self.failure_count}/{self.FAILURE_THRESHOLD}")
                
                if self.failure_count >= self.FAILURE_THRESHOLD:
                    self.recover()
            
            time.sleep(self.CHECK_INTERVAL)

if __name__ == "__main__":
    guard = IGTRWatchdog()
    guard.run()
