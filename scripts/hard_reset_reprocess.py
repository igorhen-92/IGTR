import json
from datetime import datetime
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.workers.evolution_worker import EvolutionWorker
from src.workers.diagnostic_agent import SystemicDiagnosticAgent
import os

def start_reprocess():
    print(f"[{datetime.now()}] Iniciando REPROCESSAMENTO CONTROLADO (Hard Reset V18)")
    
    db = SovereignDatabaseManager()
    
    # 5 Ativos de Teste
    ativos = ["WIN$N", "WDO$N", "PETR4", "VALE3", "ITUB4"]
    
    job_payload = {
        "assets": ativos,
        "contract": "HARD_RESET_V18",
        "phases": 4,
        "variants_per_phase": 10
    }
    
    # Limpa a base de jobs pendentes para forçar este
    with db.get_session() as s:
        s.execute(text("UPDATE evolution_jobs SET status = 'CANCELLED' WHERE status IN ('PENDING', 'PROCESSING')"))
        
        # Insere o job de reprocessamento
        res = s.execute(text("""
            INSERT INTO evolution_jobs (status, assets_json, setup_types_json, contract_used, phases, total_variants, completed_variants)
            VALUES ('PENDING', :assets, :types, 'HARD_RESET_V18', 4, 200, 0)
            RETURNING id
        """), {"assets": json.dumps(job_payload), "types": json.dumps({"types":["TREND"]})})
        job_id = res.fetchone()[0]
        s.commit()
        
    print(f"[{datetime.now()}] Job de Reprocessamento Criado: ID {job_id}")
    
    # Executa o Worker para consumir os 5 ativos
    worker = EvolutionWorker()
    while True:
        job_dict = worker.poll_for_next_asset()
        if not job_dict:
            break
        try:
            worker.process_asset(job_dict)
        except SystemExit:
            print("Worker Aborted due to HARD_ERROR. Skipping asset.")
            
    print(f"[{datetime.now()}] Reprocessamento Controlado Concluído.")
    
    # Roda diagnóstico se não houve aprovação
    agent = SystemicDiagnosticAgent()
    agent.run_diagnostic()

if __name__ == "__main__":
    start_reprocess()
