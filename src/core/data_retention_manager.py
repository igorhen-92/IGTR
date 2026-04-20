import logging
from typing import Dict, Any
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.models.ops import PipelineRun

logger = logging.getLogger("DataRetention")
logger.setLevel(logging.INFO)

class DataRetentionManager:
    """
    Motor Institucional de Retenção de Dados.
    Responsável por expurgar dados frios de mercado (D-730) sem tocar 
    na infraestrutura ou logs de operação.
    """
    
    def __init__(self):
        self.db = SovereignDatabaseManager()
        
    def execute_market_bars_cleanup(self):
        """
        Deleta registros de market_bars mais antigos que 730 dias.
        """
        logger.info("[RETENTION] Iniciando expurgo D-730 em market.market_bars...")
        
        # Como o Blueprint exige Raw SQL ou controle explícito para DDL/DML em lote,
        # usaremos SQLAlchemy text param.
        delete_sql = """
            DELETE FROM market.market_bars
            WHERE time < NOW() - INTERVAL '730 days'
        """
        
        with self.db.get_session() as session:
            try:
                result = session.execute(text(delete_sql))
                rows_deleted = result.rowcount
                
                import uuid
                from datetime import datetime

                # Materializar log em ops.pipeline_runs
                run_log = PipelineRun(
                    pipeline_name="DATA_RETENTION_CLEANUP",
                    started_at=datetime.utcnow(),
                    finished_at=datetime.utcnow(),
                    status="SUCCESS",
                    records_processed=rows_deleted,
                    errors=None,
                    correlation_id=str(uuid.uuid4())
                )
                session.add(run_log)
                session.commit()
                
                logger.info(f"[RETENTION] Expurgo concluído com sucesso. {rows_deleted} linhas removidas.")
                return rows_deleted
            except Exception as e:
                session.rollback()
                logger.error(f"[FATAL] Erro ao executar retenção de dados: {e}")
                
                import uuid
                from datetime import datetime
                run_log = PipelineRun(
                    pipeline_name="DATA_RETENTION_CLEANUP",
                    started_at=datetime.utcnow(),
                    finished_at=datetime.utcnow(),
                    status="FAILED",
                    records_processed=0,
                    errors=str(e)[:2000],
                    correlation_id=str(uuid.uuid4())
                )
                session.add(run_log)
                session.commit()
                return -1

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    from dotenv import load_dotenv
    load_dotenv()
    manager = DataRetentionManager()
    manager.execute_market_bars_cleanup()
