import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SetupMutationJob, SetupSearchPolicy, SetupExperiment, SetupEventLog

class Wave1QueueManager:
    """Gerencia a Fila de Mutação com SELECT ... FOR UPDATE SKIP LOCKED"""
    
    @staticmethod
    def enqueue_job(session, target_instance_id: str, experiment_id: str = None, 
                    product_id: str = None, instrument_id: int = None, timeframe: str = "1h", 
                    priority: int = 0, correlation_id: str = None) -> SetupMutationJob:
        if not correlation_id:
            correlation_id = str(uuid.uuid4())
        job = SetupMutationJob(
            status="QUEUED",
            target_instance_id=target_instance_id,
            experiment_id=experiment_id,
            product_id=product_id,
            instrument_id=instrument_id,
            timeframe=timeframe,
            priority=priority,
            idempotency_key=str(uuid.uuid4()),
            correlation_id=str(uuid.uuid4())
        )
        session.add(job)
        session.flush()
        
        # Event Bus
        evt = SetupEventLog(
            correlation_id=job.correlation_id,
            event_type="job.queued",
            payload_jsonb={"job_id": job.job_id, "instance": target_instance_id}
        )
        session.add(evt)
        return job

    @staticmethod
    def pickup_job(session, worker_id: str) -> SetupMutationJob:
        """Faz Pickup de um Job da Fila (ou Stale Lease) com Lock Atômico."""
        
        from src.core.wave1_health import Wave1CircuitBreaker
        if Wave1CircuitBreaker.is_frozen(session):
            print(f"[{worker_id}] QUEUE THROTTLED: Global Health is FROZEN. Circuit Breaker is active.")
            return None
        
        # Busca o primeiro job QUEUED ou com LEASE vencido
        query = text("""
            SELECT job_id 
            FROM igtr.setup_mutation_jobs
            WHERE status = 'QUEUED' 
               OR (status = 'LEASED' AND lease_expires_at < NOW())
            ORDER BY priority DESC, created_at ASC
            FOR UPDATE SKIP LOCKED
            LIMIT 1
        """)
        
        result = session.execute(query).fetchone()
        if not result:
            return None
            
        job_id = result[0]
        
        job = session.query(SetupMutationJob).filter_by(job_id=job_id).first()
        job.status = "LEASED"
        job.lease_owner = worker_id
        job.lease_expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)
        job.started_at = datetime.now(timezone.utc)
        
        session.flush()
        
        evt = SetupEventLog(
            correlation_id=job.correlation_id,
            event_type="job.leased",
            payload_jsonb={"job_id": job.job_id, "worker_id": worker_id}
        )
        session.add(evt)
        return job

    @staticmethod
    def mark_completed(session, job: SetupMutationJob):
        job.status = "COMPLETED"
        job.finished_at = datetime.now(timezone.utc)
        job.lease_expires_at = None
        
        evt = SetupEventLog(
            correlation_id=job.correlation_id,
            event_type="job.completed",
            payload_jsonb={"job_id": job.job_id}
        )
        session.add(evt)

    @staticmethod
    def mark_failed(session, job: SetupMutationJob, error_msg: str):
        job.retry_count += 1
        job.last_error = error_msg
        
        if job.retry_count >= job.max_retries:
            job.status = "DEAD_LETTER"
            job.dead_letter_reason = f"Max retries reached. Last error: {error_msg}"
            job.lease_expires_at = None
            job.finished_at = datetime.now(timezone.utc)
            
            evt = SetupEventLog(
                correlation_id=job.correlation_id,
                event_type="job.dead_lettered",
                payload_jsonb={"job_id": job.job_id, "error": error_msg}
            )
            session.add(evt)
        else:
            job.status = "QUEUED" # Retrying
            job.lease_owner = None
            job.lease_expires_at = None
            
            evt = SetupEventLog(
                correlation_id=job.correlation_id,
                event_type="job.failed",
                payload_jsonb={"job_id": job.job_id, "error": error_msg, "retry": job.retry_count}
            )
            session.add(evt)

    @staticmethod
    def consume_budget_safely(session, parent_version_id: str, policy: SetupSearchPolicy) -> bool:
        """
        Consumo Atômico de Budget.
        Usa COUNT() com FOR UPDATE no experimento ou travamento similar.
        No Postgres não se faz SELECT COUNT(*) FOR UPDATE de forma simples, mas podemos
        travar o parent_version ou o SetupSearchPolicy.
        """
        # Lock atômico na política de busca para esta versão/instância
        locked_policy = session.query(SetupSearchPolicy).filter_by(policy_id=policy.policy_id).with_for_update().first()
        
        experiments_count = session.query(SetupExperiment).filter_by(parent_version_id=parent_version_id).count()
        if experiments_count >= locked_policy.mutation_budget:
            return False
            
        return True
