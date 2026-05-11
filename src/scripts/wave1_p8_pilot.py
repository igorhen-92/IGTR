import os
import time
import threading
import traceback
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import (
    SetupProduct, SetupType, SetupInstance, SetupVersion, 
    SetupSearchPolicy, SetupParameterBound, SetupMutationJob,
    SystemHealthSnapshot, SetupCircuitBreakerEvent
)
from src.core.state_machine import SetupState
from src.core.wave1_queue import Wave1QueueManager
from src.core.wave1_mutation_engine import Wave1MutationEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent, IGTREvidenceCustodianAgent, IGTRAIAgent
from src.core.wave1_health import Wave1CircuitBreaker

CHAOS_MODE = True

def worker_process(worker_name: str, max_iterations: int = 10):
    """Worker con Chaos Hooks e Circuit Breaker Checking."""
    db = SovereignDatabaseManager()
    
    for i in range(max_iterations):
        try:
            with db.get_session() as session:
                # 1. Health Intelligence Check
                global_status = Wave1CircuitBreaker.check_global_health(session)
                session.commit() # Commit health snapshot
            
            with db.get_session() as session:
                job = Wave1QueueManager.pickup_job(session, worker_name)
                if not job:
                    print(f"[{worker_name}] Nenhum job disponível ou Fila Throttled. Aguardando...")
                    time.sleep(2)
                    continue
                    
                print(f"[{worker_name}] Iniciando Job {job.job_id} (Asset: {job.correlation_id})")
                
                # Chaos Engineering: Matar Worker no meio do RUNNING
                if CHAOS_MODE and random.random() < 0.15:
                    print(f"[{worker_name}] 💥 CHAOS HOOK ATIVADO: Simulando Crash Hard do Worker (OOM/Sigterm)!")
                    # Sai do loop da thread para simular que ela morreu sem dar mark_failed
                    # Isso forçará o Stale Lease Recovery depois de 5 minutos
                    # Para o piloto, vamos apenas alterar o lease_expires_at para um tempo no passado
                    job.lease_expires_at = datetime.now(timezone.utc) - timedelta(minutes=10)
                    session.commit()
                    break 
                
                inst_id = job.target_instance_id
                parent_ver = session.query(SetupVersion).filter_by(instance_id=inst_id).first()
                policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst_id).first()
                
                current_metrics = {"winrate": 0.35, "profit_factor": 0.9, "sharpe": -0.1}
                
                try:
                    # Chaos Engineering: Timeout Artificial da IA
                    if CHAOS_MODE and random.random() < 0.15:
                        print(f"[{worker_name}] 💥 CHAOS HOOK ATIVADO: Simulando LLM Timeout / Network Partition!")
                        raise RuntimeError("LLM API Timeout (Chaos)")
                        
                    llm_json, llm_log_id = IGTRAIAgent.generate_mutation_hypothesis(session, inst_id, current_metrics)
                    
                    rationale = llm_json.get("rationale", "")
                    proposed_delta = llm_json.get("proposed_delta", {})
                    
                    exp = Wave1MutationEngine.propose_and_lock_mutation(
                        session=session,
                        parent_version=parent_ver,
                        policy=policy,
                        ai_rationale=rationale,
                        proposed_delta=proposed_delta
                    )
                    
                    # Backtest Vectorizado (Simulado para não estourar OOM)
                    time.sleep(1)
                    
                    # Chaos Engineering: DB Connection Interruption no Backtest
                    if CHAOS_MODE and random.random() < 0.10:
                        print(f"[{worker_name}] 💥 CHAOS HOOK ATIVADO: Conexão DB Perdida no meio do Backtest!")
                        raise Exception("Lost connection to PostgreSQL server")
                        
                    leaderboard_status = IGTRQuantIntegrityAgent.evaluate_for_promotion({"winrate": 0.5, "sharpe": 1.1})
                    exp.result_status = leaderboard_status
                    exp.finished_at = datetime.now(timezone.utc)
                    
                    evidence_id = IGTREvidenceCustodianAgent.persist_evidence(
                        session, parent_ver.version_id, f"# Evidence P8\nWorker: {worker_name}\nJob: {job.job_id}"
                    )
                    exp.evidence_ref = evidence_id
                    
                    Wave1QueueManager.mark_completed(session, job)
                    session.commit()
                    print(f"[{worker_name}] Job {job.job_id} CONCLUIDO.")
                    
                except ValueError as ve:
                    Wave1QueueManager.mark_failed(session, job, f"HALLUCINATION_REJECTED: {ve}")
                    session.commit()
                except RuntimeError as re:
                    Wave1QueueManager.mark_failed(session, job, str(re))
                    session.commit()
                except Exception as e:
                    Wave1QueueManager.mark_failed(session, job, str(e))
                    session.commit()
                    
        except Exception as e:
            print(f"[{worker_name}] Fatal Error: {e}")
            break

def run_p8_pilot():
    from datetime import timedelta
    print("--- IGTR WAVE 1 P8: OBSERVABILITY, RESILIENCE & CHAOS ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # P8 Setup
        prod = session.query(SetupProduct).filter_by(ticker_base="CHAOS_TEST").first()
        if not prod:
            prod = SetupProduct(ticker_base="CHAOS_TEST")
            session.add(prod)
            
        stype = session.query(SetupType).filter_by(logical_name="SMA P8 Resilience").first()
        if not stype:
            stype = SetupType(product_id=prod.product_id, logical_name="SMA P8 Resilience")
            session.add(stype)
            
        inst = session.query(SetupInstance).filter_by(type_id=stype.type_id).first()
        if not inst:
            inst = SetupInstance(type_id=stype.type_id)
            session.add(inst)
            
        parent_ver = session.query(SetupVersion).filter_by(instance_id=inst.instance_id).first()
        if not parent_ver:
            parent_ver = SetupVersion(instance_id=inst.instance_id, parameters_jsonb={"fast_sma": 10, "slow_sma": 50}, status=SetupState.FROZEN)
            session.add(parent_ver)
            
        policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst.instance_id).first()
        if not policy:
            policy = SetupSearchPolicy(instance_id=inst.instance_id, mutation_budget=50, compute_budget=50, stopping_criteria="Target Sharpe >= 2.0")
            b1 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="fast_sma", min_value=5.0, max_value=25.0, step_size=1.0)
            b2 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="slow_sma", min_value=30.0, max_value=100.0, step_size=5.0)
            session.add_all([policy, b1, b2])

        session.commit()
        
        # Injetar 20 Jobs na fila para 10 ativos (2 mutações cada)
        assets = [f"ASSET_{i}" for i in range(1, 11)]
        for asset in assets:
            for i in range(2):
                Wave1QueueManager.enqueue_job(session, target_instance_id=inst.instance_id, correlation_id=asset)
        session.commit()
        print(f"[+] 20 Jobs inseridos na fila para Teste de Pressão.")

    # Spawn 3 Workers
    w1 = threading.Thread(target=worker_process, args=("Worker-Alpha", 15))
    w2 = threading.Thread(target=worker_process, args=("Worker-Beta", 15))
    w3 = threading.Thread(target=worker_process, args=("Worker-Gamma", 15))
    
    w1.start()
    w2.start()
    w3.start()
    
    w1.join()
    w2.join()
    w3.join()
    
    print("[+] Concorrência sob Caos Finalizada.")
    
    # Verificar Resultados de Saúde
    with db.get_session() as session:
        completed = session.query(SetupMutationJob).filter_by(status="COMPLETED").count()
        failed = session.query(SetupMutationJob).filter_by(status="FAILED").count()
        queued = session.query(SetupMutationJob).filter_by(status="QUEUED").count()
        dlq = session.query(SetupMutationJob).filter_by(status="DEAD_LETTER").count()
        
        last_snap = session.query(SystemHealthSnapshot).order_by(SystemHealthSnapshot.recorded_at.desc()).first()
        score = last_snap.global_health_score if last_snap else "UNKNOWN"
        
        breakers = session.query(SetupCircuitBreakerEvent).count()
        
        print(f"[!] Status Final da Queue -> COMPLETED: {completed}, FAILED: {failed}, QUEUED: {queued}, DLQ: {dlq}")
        print(f"[!] Ultimo Global Health Score: {score}")
        print(f"[!] Total de Circuit Breaker Events: {breakers}")

if __name__ == "__main__":
    run_p8_pilot()
