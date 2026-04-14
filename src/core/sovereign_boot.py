import subprocess
import sys
import os
import time
import signal
from src.core.env_manager import EnvManager

class SovereignBoot:
    """Epic 8: Sovereign Master Boot & Process Controller."""
    
    def __init__(self):
        self.processes = []
        self.is_running = True

    def start_dashboard(self):
        print("🚀 [BOOT] Iniciando Dashboard (Porta 8000)...")
        # .venv/Scripts/python.exe -m uvicorn src.dashboard.app:app --port 8000 --host 127.0.0.1
        cmd = [sys.executable, "-m", "uvicorn", "src.dashboard.app:app", "--port", "8000", "--host", "127.0.0.1"]
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        self.processes.append(p)
        return p

    def start_watchdog(self):
        print("🛡️ [BOOT] Iniciando Watchdog de Resiliência...")
        # .venv/Scripts/python.exe src/core/watchdog.py
        cmd = [sys.executable, "src/core/watchdog.py"]
        p = subprocess.Popen(cmd)
        self.processes.append(p)
        return p

    def run(self):
        # 1. Limpeza de processos zumbis na porta 8000 se houver (Windows)
        try:
            subprocess.run(["taskkill", "/F", "/IM", "python.exe", "/T"], capture_output=True)
            time.sleep(1)
        except: pass

        self.start_dashboard()
        time.sleep(5) # Delay p/ dashboard bindar a porta
        self.start_watchdog()

        print("\n✅ IGTR SOVEREIGN SYSTEM ONLINE (24/7 Mode)")
        print("💡 Pressione Ctrl+C para encerrar todas as instâncias de forma segura.\n")

        try:
            while self.is_running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.shutdown()

    def shutdown(self):
        print("\n🛑 [SHUTDOWN] Encerrando instâncias IGTR...")
        self.is_running = False
        for p in self.processes:
            p.terminate()
        sys.exit(0)

if __name__ == "__main__":
    # Garantir que estamos na raiz p/ os imports relativos funcionarem se o PYTHONPATH=. estiver setado
    boot = SovereignBoot()
    boot.run()
