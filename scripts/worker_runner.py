import time
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from src.workers.evolution_worker import EvolutionWorker

def run_worker():
    print(f"[{datetime.now()}] Inicializando Worker Slave na PM2...")
    worker = EvolutionWorker()
    
    while True:
        try:
            job_dict = worker.poll_for_next_asset()
            if job_dict:
                worker.process_asset(job_dict)
            else:
                time.sleep(5)
            sys.stdout.flush()
        except Exception as e:
            print(f"[{datetime.now()}] Erro no Worker: {e}")
            sys.stdout.flush()
            time.sleep(10)

if __name__ == "__main__":
    run_worker()
