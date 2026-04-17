import time
import os
import sys
from dotenv import load_dotenv

load_dotenv('.env')

# Garante que o Python encontre a pasta 'src' no Render (Linux Standard)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

try:
    from src.services.evolution.setup_evolution_engine import SetupEvolutionEngine
except ImportError as e:
    print(f"[WARN] [WORKER] Alerta de Importação: {e}. Verifique a estrutura de pacotes.")
    SetupEvolutionEngine = None

def main():
    print("[WORKER] IGTR Sovereign Engine - Iniciando Operação 24/7...")
    
    if not SetupEvolutionEngine:
        print("[FAIL] [WORKER] Abortando: O motor 'SetupEvolutionEngine' não foi localizado.")
        return

    try:
        engine = SetupEvolutionEngine()
        print("[OK] [WORKER] Motor de Evolução carregado e pronto.")
    except Exception as e:
        print(f"[FAIL] [WORKER] Falha crítica ao instanciar o motor: {e}")
        return

    while True:
        try:
            current_time = time.ctime()
            print(f"[SYNC] [WORKER] Ciclo Ativo: {current_time} | Status: IDLE_WAITING")
            # Aqui entrará a lógica engine.process_evolution() nas próximas ondas
            time.sleep(3600) # Intervalo de 1 hora
        except Exception as e:
            print(f"[WARN] [WORKER] Erro no ciclo: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
