import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from src.core.autonomous_engine_v8 import SelfImprovementEngine

def run_marathon(cycles=30):
    print(f"🚀 INICIANDO MARATONA DE SOBERANIA: {cycles} CICLOS")
    for i in range(cycles):
        print(f"\n--- CICLO {i+1}/{cycles} ---")
        eng = SelfImprovementEngine()
        eng.run_epoch()
        time.sleep(0.1)
    print("\n🏁 MARATONA CONCLUÍDA COM SUCESSO.")

if __name__ == "__main__":
    run_marathon(30)
