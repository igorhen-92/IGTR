from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SystemHealthSnapshot, SetupCircuitBreakerEvent, SetupMutationJob, SetupLLMInferenceLog

class Wave1CircuitBreaker:
    """Implementa Throttling e Health Intelligence para proteger a máquina soberana."""
    
    @staticmethod
    def check_global_health(session) -> str:
        """Calcula o status atual do sistema e retorna HEALTHY, DEGRADED, CRITICAL ou FROZEN."""
        
        # 1. Queue Saturação (Se tiver mais de 500 jobs ou alta taxa de DLQ)
        queued = session.query(SetupMutationJob).filter_by(status="QUEUED").count()
        dlq_count = session.query(SetupMutationJob).filter_by(status="DEAD_LETTER").count()
        
        # 2. AI Hallucination & Timeout Rate (últimos 15 min)
        time_threshold = datetime.now(timezone.utc) - timedelta(minutes=15)
        recent_llm_failed = session.query(SetupLLMInferenceLog).filter(
            SetupLLMInferenceLog.status == "FAILED",
            SetupLLMInferenceLog.started_at >= time_threshold
        ).count()
        
        recent_llm_total = session.query(SetupLLMInferenceLog).filter(
            SetupLLMInferenceLog.started_at >= time_threshold
        ).count()
        
        # Avaliação Heurística
        global_status = "HEALTHY"
        queue_status = "HEALTHY"
        ai_status = "HEALTHY"
        
        if queued > 100:
            queue_status = "DEGRADED"
        if dlq_count > 50:
            queue_status = "CRITICAL"
            global_status = "CRITICAL"
        if dlq_count > 200:
            queue_status = "FROZEN"
            global_status = "FROZEN"
            
        if recent_llm_total > 0:
            fail_rate = recent_llm_failed / recent_llm_total
            if fail_rate > 0.3:
                ai_status = "DEGRADED"
            if fail_rate > 0.6:
                ai_status = "CRITICAL"
                global_status = "CRITICAL"
            if fail_rate > 0.9 and recent_llm_total >= 5:
                ai_status = "FROZEN"
                global_status = "FROZEN"
                Wave1CircuitBreaker.trip_breaker(session, "AI_HALLUCINATION_BREAKER", "FROZEN", ">90%", f"{fail_rate*100}%")

        # Snapshot
        snap = SystemHealthSnapshot(
            global_health_score=global_status,
            quant_health_score="HEALTHY",
            ai_health_score=ai_status,
            queue_health_score=queue_status,
            db_health_score="HEALTHY",
            vitals_jsonb={
                "queued_depth": queued,
                "dlq_count": dlq_count,
                "recent_llm_fail_rate": (recent_llm_failed / recent_llm_total) if recent_llm_total > 0 else 0
            }
        )
        session.add(snap)
        
        return global_status

    @staticmethod
    def trip_breaker(session, breaker_name: str, status: str, threshold: str, current: str):
        # Evita flood de eventos repetidos do mesmo breaker
        last = session.query(SetupCircuitBreakerEvent).filter_by(breaker_name=breaker_name).order_by(SetupCircuitBreakerEvent.tripped_at.desc()).first()
        if last and last.status == status:
            return # Já está desarmado com esse status
            
        evt = SetupCircuitBreakerEvent(
            breaker_name=breaker_name,
            status=status,
            threshold_value=threshold,
            current_value=current
        )
        session.add(evt)
        session.flush()

    @staticmethod
    def is_frozen(session) -> bool:
        """Verifica se há algum Circuit Breaker em FROZEN ativo."""
        # Podemos cachear isso na memória ou verificar o último SystemHealthSnapshot
        last_snap = session.query(SystemHealthSnapshot).order_by(SystemHealthSnapshot.recorded_at.desc()).first()
        if last_snap and last_snap.global_health_score == "FROZEN":
            return True
        return False
