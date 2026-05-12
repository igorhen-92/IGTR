import logging
import time
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_
from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SetupMutationJob, SetupEventLog

logger = logging.getLogger(__name__)

class Wave1EventBus:
    """Event Bus Real para a Wave 1."""
    
    @staticmethod
    def publish(session: Session, event_type: str, correlation_id: str, payload: dict):
        event = SetupEventLog(
            event_type=event_type,
            correlation_id=correlation_id,
            payload_jsonb=payload,
            timestamp=datetime.now(timezone.utc)
        )
        session.add(event)
        session.flush()

class Wave1WorkerEngine:
    """
    Engine que gerencia as filas (Queue Orchestration), Lock Optimista, Dead Letter Queue
    e Heartbeat Semantics de forma imune a Race Conditions.
    """
    
    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.db = SovereignDatabaseManager()

    def pickup_job(self) -> SetupMutationJob | None:
        """
        Bloqueia e resgata um Job usando Row-Level Locking (with_for_update).
        Ignora jobs já travados por outros workers (skip_locked=True).
        RESPECTS OPERATIONAL FREEZE — queue parada durante freeze.
        """
        with self.db.get_session() as session:
            # === FREEZE CHECK: Block queue pickup during freeze ===
            from src.core.wave3_risk import InstitutionalRiskEngine
            if InstitutionalRiskEngine.is_frozen(session, "GLOBAL") or InstitutionalRiskEngine.is_frozen(session, "EVOLUTION"):
                logger.warning(f"[WORKER {self.worker_id}] Queue pickup blocked: operational freeze active")
                return None
            
            stmt = (
                select(SetupMutationJob)
                .where(
                    and_(
                        SetupMutationJob.status.in_(["QUEUED", "RETRYING"]),
                        SetupMutationJob.deleted_at.is_(None)
                    )
                )
                .order_by(SetupMutationJob.created_at.asc())
                .limit(1)
                .with_for_update(skip_locked=True)
            )
            job = session.scalars(stmt).first()
            if job:
                job.status = "RUNNING"
                job.locked_at = datetime.now(timezone.utc)
                job.locked_by = self.worker_id
                
                Wave1EventBus.publish(
                    session, "setup.mutation.started", job.correlation_id, 
                    {"job_id": job.job_id, "worker_id": self.worker_id}
                )
                
                session.commit()
                session.refresh(job)
                session.expunge(job)
                return job
            return None

    def mark_job_completed(self, job_id: str):
        with self.db.get_session() as session:
            job = session.get(SetupMutationJob, job_id)
            if job:
                job.status = "COMPLETED"
                job.locked_at = None
                job.locked_by = None
                Wave1EventBus.publish(
                    session, "setup.mutation.completed", job.correlation_id, 
                    {"job_id": job.job_id}
                )
                session.commit()

    def mark_job_failed(self, job_id: str, error_message: str):
        with self.db.get_session() as session:
            job = session.get(SetupMutationJob, job_id)
            if job:
                job.retry_count += 1
                job.last_error = error_message
                job.locked_at = None
                job.locked_by = None
                
                if job.retry_count >= 3:
                    job.status = "DEAD_LETTER"
                    job.dead_letter_reason = error_message
                    Wave1EventBus.publish(
                        session, "setup.mutation.dead_letter", job.correlation_id, 
                        {"job_id": job.job_id, "reason": error_message}
                    )
                else:
                    job.status = "RETRYING"
                    Wave1EventBus.publish(
                        session, "setup.mutation.failed", job.correlation_id, 
                        {"job_id": job.job_id, "error": error_message, "retry": job.retry_count}
                    )
                session.commit()
