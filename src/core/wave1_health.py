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

        # 3. Economic Governance & Search ROI (P9)
        total_ai_logs = session.query(SetupLLMInferenceLog).all()
        total_cost = sum(log.estimated_cost for log in total_ai_logs)
        
        # Quantas mutações foram "CANDIDATE_FOR_REVIEW"?
        from src.models.wave1 import SetupExperiment
        useful_mutations = session.query(SetupExperiment).filter_by(result_status="CANDIDATE_FOR_REVIEW").count()
        total_mutations = session.query(SetupExperiment).count()
        
        useful_rate = (useful_mutations / total_mutations) if total_mutations > 0 else 0
        
        # Hard Limit Diário de Custo ($5.00)
        if total_cost > 5.0:
            global_status = "FROZEN"
            Wave1CircuitBreaker.trip_breaker(session, "ECONOMIC_BREAKER", "FROZEN", "$5.00", f"${total_cost:.2f}")
            
        # Search Stagnation: Se testamos 20 vezes e o aproveitamento é menor que 5%
        if total_mutations >= 20 and useful_rate < 0.05:
            global_status = "FROZEN"
            Wave1CircuitBreaker.trip_breaker(session, "SEARCH_STAGNATION_BREAKER", "FROZEN", "5%", f"{useful_rate*100:.1f}%")
            
            # [P10 SOFT RECOVERY]
            # O sistema vai expurgar os Jobs de Fila "QUEUED" não processados dessa versão 
            # e mandar uma mensagem para a DLQ dizendo "KILLED_BY_STAGNATION" para limpar o backlog infinito.
            count_purged = session.query(SetupMutationJob).filter_by(status="QUEUED").update(
                {"status": "DEAD_LETTER", "dead_letter_reason": "KILLED_BY_STAGNATION"},
                synchronize_session=False
            )
            if count_purged > 0:
                print(f"[SOFT RECOVERY] Expurgados {count_purged} jobs QUEUED para economizar budget e CPU.")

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
                "recent_llm_fail_rate": (recent_llm_failed / recent_llm_total) if recent_llm_total > 0 else 0,
                "total_ai_cost": total_cost,
                "useful_mutation_rate": useful_rate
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
