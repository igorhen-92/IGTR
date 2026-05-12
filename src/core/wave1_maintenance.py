import logging
from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from src.models.wave1 import SetupMutationJob, SystemHealthSnapshot, SetupCircuitBreakerEvent, SetupLLMInferenceLog

logger = logging.getLogger(__name__)

class Wave1GarbageCollector:
    """Políticas de Pruning e Archival para evitar Database Bloat a longo prazo."""

    @staticmethod
    def prune_old_jobs(session, hours_completed=24, hours_dlq=168):
        """Limpa da fila os jobs COMPLETED velhos e DLQ extremamente velhas (1 semana)."""
        time_completed = datetime.now(timezone.utc) - timedelta(hours=hours_completed)
        time_dlq = datetime.now(timezone.utc) - timedelta(hours=hours_dlq)
        
        # Prune Completed
        count_completed = session.query(SetupMutationJob).filter(
            SetupMutationJob.status == "COMPLETED",
            SetupMutationJob.updated_at <= time_completed
        ).delete(synchronize_session=False)
        
        # Prune DLQ
        count_dlq = session.query(SetupMutationJob).filter(
            SetupMutationJob.status == "DEAD_LETTER",
            SetupMutationJob.updated_at <= time_dlq
        ).delete(synchronize_session=False)
        
        if count_completed > 0 or count_dlq > 0:
            logger.info(f"[GARBAGE COLLECTOR] Pruned {count_completed} COMPLETED jobs and {count_dlq} DLQ jobs.")
        
        return count_completed, count_dlq

    @staticmethod
    def prune_health_snapshots(session, hours_old=72):
        """Mantém apenas as métricas de saúde e breakers recentes para economizar Storage."""
        time_limit = datetime.now(timezone.utc) - timedelta(hours=hours_old)
        
        count_snap = session.query(SystemHealthSnapshot).filter(
            SystemHealthSnapshot.recorded_at <= time_limit
        ).delete(synchronize_session=False)
        
        count_breaker = session.query(SetupCircuitBreakerEvent).filter(
            SetupCircuitBreakerEvent.tripped_at <= time_limit
        ).delete(synchronize_session=False)
        
        if count_snap > 0 or count_breaker > 0:
            logger.info(f"[GARBAGE COLLECTOR] Pruned {count_snap} Snapshots and {count_breaker} Breaker Events.")
            
        return count_snap, count_breaker
        
    @staticmethod
    def prune_ai_logs(session, hours_old=168):
        """Deleta os Token Logs após 1 semana, pois o JSON delta do Experiment é o SSOT importante."""
        time_limit = datetime.now(timezone.utc) - timedelta(hours=hours_old)
        count_logs = session.query(SetupLLMInferenceLog).filter(
            SetupLLMInferenceLog.started_at <= time_limit
        ).delete(synchronize_session=False)
        
        if count_logs > 0:
            logger.info(f"[GARBAGE COLLECTOR] Pruned {count_logs} AI Inference Logs.")
        
        return count_logs
        
    @staticmethod
    def run_full_cleanup(session):
        """Executa a rotina completa de manutenção do banco."""
        c_jobs, d_jobs = Wave1GarbageCollector.prune_old_jobs(session)
        s_snap, b_evts = Wave1GarbageCollector.prune_health_snapshots(session)
        l_logs = Wave1GarbageCollector.prune_ai_logs(session)
        
        total = c_jobs + d_jobs + s_snap + b_evts + l_logs
        session.commit()
        return total
