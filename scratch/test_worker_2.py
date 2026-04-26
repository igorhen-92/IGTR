import sys
sys.path.insert(0, 'c:/Projetos/IGTR')
from dotenv import load_dotenv
load_dotenv()
from src.workers.evolution_worker import EvolutionWorker
worker = EvolutionWorker()
job_node = {
    'id': 'JOB-12345678',
    'asset': 'VALE3',
    'setup_types_json': '["TREND"]',
    'contract_used': 'B3',
    'phases': 4
}
worker.process_asset(job_node)
