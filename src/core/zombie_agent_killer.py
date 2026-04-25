import psutil
import time
from datetime import datetime

# V13 MASTER BACKLOG (Item 1)
# Zumbi Agent Detection: Mata processos isolados criados pelo PM2 que pararam de responder.
# Criterio: Tempo de criação > 10 minutos (600s) sem matar-se naturalmente.

MAX_LIFETIME_SECONDS = 600

def kill_zombie_agents():
    print(f"[{datetime.now()}] Iniciando Varredura Zumbi - Proc Listando...")
    killed_count = 0
    now = time.time()
    
    for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
        try:
            cmdline = proc.info.get('cmdline') or []
            # Procura workers de evolução (adapte se a flag for diferente)
            # PM2 costuma chamar python acompanhado do script name (ex: ai_orchestrator.py)
            cmd_str = " ".join(cmdline).lower()
            
            is_worker = "igtr_workforce" in cmd_str or "ai_orchestrator.py" in cmd_str or "ci_reviewer_agent.py" in cmd_str
            
            if is_worker:
                uptime = now - proc.info['create_time']
                if uptime > MAX_LIFETIME_SECONDS:
                    print(f"[ZOMBIE DETECTED] PID: {proc.info['pid']} | Uptime: {uptime:.1f}s | Comm: {cmd_str}")
                    proc.terminate() # Envia SIGTERM (Graceful Kill)
                    proc.wait(timeout=3)
                    killed_count += 1
                    print(f" -> Processo {proc.info['pid']} exterminado.")
                else:
                    pass # Still healthy inside timeframe
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
            
    print(f"[{datetime.now()}] Varredura concluída. Zumbis Abatidos: {killed_count}")

if __name__ == "__main__":
    kill_zombie_agents()
