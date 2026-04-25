import os
import sys
import logging

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ForceDailyRun")

def run():
    load_dotenv()
    
    logger.info("Verificando variaveis criticas antes do bypass de agendamento...")
    if not os.getenv("DATABASE_URL") or not os.getenv("TELEGRAM_BOT_TOKEN"):
        logger.error("Variaveis de ambiente nao encontradas. Abortando.")
        sys.exit(1)
        
    import subprocess
    cleaner_path = os.path.join(PROJECT_ROOT, "scripts", "repo_cleaner.py")
    if os.path.exists(cleaner_path):
        logger.info("⚠️ [D+0] Trigerando motor de Higiene do Repositorio (Repo Cleaner)...")
        subprocess.run([sys.executable, cleaner_path], check=False)

    from src.utils.time_utils import get_now_brt
    today_str = get_now_brt().strftime('%Y-%m-%d')
    logger.info(f"Iniciando execucao manual para o dia {today_str}")

    from src.core.database_manager import SovereignDatabaseManager
    from src.models.ops import PipelineExecutionLock

    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # Remover o lock se houver para permitir a reexecucao hoje no disparo avulso
        lock = session.query(PipelineExecutionLock).filter_by(execution_date=today_str).first()
        if lock:
            logger.info("Sobrescrevendo trava do pipeline para permitir disparo reincidente...")
            session.delete(lock)
            session.commit()

    from src.core.daily_operational_flow import DailyOperationalOrchestrator
    try:
        orch = DailyOperationalOrchestrator()
        decision_id, report = orch.run_daily_flow()
        logger.info(f"Processamento concluido! Decisao: {decision_id}")
    except Exception as e:
        logger.error(f"Erro catastrofico no orquestrador: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run()
