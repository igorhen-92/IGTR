import os
import sys
import subprocess
from datetime import datetime

# Garante path relacional
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

def run_continuous_market_data_loop():
    """
    IGTR: Orquestrador Contínuo de Market Data.
    Ele funciona como um "coração" para as rotinas isoladas:
    1. Chama o sincronizador para preencher (D-1).
    2. Chama o Housekeeping para expurgar ( < D-730).
    """
    print(f"[{datetime.now().isoformat()}] === INICIANDO MALHA DE MARKET DATA ORQUESTRADA ===")
    
    script_dir = os.path.dirname(__file__)
    
    # Etapa 1: Inserção de dados novos (Data Sync)
    sync_script = os.path.join(script_dir, "data_sync_v18.py")
    if os.path.exists(sync_script):
        print(f"[{datetime.now().isoformat()}] -> Acionando Data Sync (Preenchimento até D-1)...")
        try:
            subprocess.run([sys.executable, sync_script], check=True)
        except Exception as e:
            print(f"[ERRO] Falha no Data Sync: {e}")
    else:
        print("[ERRO] Script data_sync_v18.py não encontrado.")
        
    # Etapa 2: Expurgo dos Antigos (D-730)
    housekeep_script = os.path.join(script_dir, "market_data_housekeeping.py")
    if os.path.exists(housekeep_script):
        print(f"\n[{datetime.now().isoformat()}] -> Acionando Housekeeping (Expurgo de base anterior a D-730)...")
        try:
            subprocess.run([sys.executable, housekeep_script], check=True)
        except Exception as e:
            print(f"[ERRO] Falha no Housekeeping: {e}")
    else:
        print("[ERRO] Script market_data_housekeeping.py não encontrado.")
        
    print(f"[{datetime.now().isoformat()}] === MALHA ESTRUTURAL REGULARIZADA COM SUCESSO ===")

if __name__ == "__main__":
    run_continuous_market_data_loop()
