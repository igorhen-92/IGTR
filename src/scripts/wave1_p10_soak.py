import os
import time
import threading
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import (
    SetupProduct, SetupType, SetupInstance, SetupVersion, 
    SetupSearchPolicy, SetupParameterBound, SetupMutationJob,
    SystemHealthSnapshot, SetupCircuitBreakerEvent, SetupExperiment
)
from src.core.state_machine import SetupState
from src.core.wave1_queue import Wave1QueueManager
from src.core.wave1_mutation_engine import Wave1MutationEngine
from src.core.wave1_health import Wave1CircuitBreaker
from src.core.wave1_maintenance import Wave1GarbageCollector

def p10_worker_process(worker_name: str, max_iterations: int = 200):
    """Worker para Soak Test (Execução de Longo Curso)."""
    db = SovereignDatabaseManager()
    
    for i in range(max_iterations):
        try:
            with db.get_session() as session:
                global_status = Wave1CircuitBreaker.check_global_health(session)
                session.commit()
            
            with db.get_session() as session:
                job = Wave1QueueManager.pickup_job(session, worker_name)
                if not job:
                    # Se congelar ou fila vazia
                    time.sleep(1)
                    continue
                
                # A cada 50 iterações, executa o Garbage Collector para simular durabilidade de dias
                if i > 0 and i % 50 == 0:
                    print(f"[{worker_name}] [GC] Executando Garbage Collection em Background...")
                    # Simula tempo passado para forçar exclusão de itens de minutos atrás
                    c, d = Wave1GarbageCollector.prune_old_jobs(session, hours_completed=-1, hours_dlq=-1) # horas negativas apagam o que acabou de ser feito, forçando o teste
                    session.commit()
                    
                inst_id = job.target_instance_id
                parent_ver = session.query(SetupVersion).filter_by(instance_id=inst_id).first()
                policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst_id).first()
                
                try:
                    # Simulando o LLM com chance de Timeout e Hallucination (Chaos contínuo)
                    if random.random() < 0.05:
                        raise RuntimeError("LLM API Timeout (Soak Chaos)")
                    
                    proposed_delta = {"fast_sma": float(random.randint(5, 25)), "slow_sma": float(random.randint(30, 100))}
                    
                    exp = Wave1MutationEngine.propose_and_lock_mutation(
                        session=session,
                        parent_version=parent_ver,
                        policy=policy,
                        ai_rationale="Soak Test Mutation",
                        proposed_delta=proposed_delta
                    )
                    
                    # Backtest Vectorizado (Simulado rápido para soak)
                    time.sleep(0.05)
                    
                    from src.core.wave1_agents import IGTRQuantIntegrityAgent
                    # Simulando as métricas de volta
                    if random.random() < 0.1:
                        metrics = {"winrate": 0.5, "sharpe": 2.5, "max_drawdown": 0.6} # High Sharpe, DD Alto -> ROBUSTNESS_REJECTED
                    else:
                        metrics = {"winrate": 0.5, "sharpe": 1.5, "max_drawdown": 0.2} # CANDIDATE
                        
                    leaderboard_status = IGTRQuantIntegrityAgent.evaluate_for_promotion(metrics)
                    exp.result_status = leaderboard_status
                    exp.finished_at = datetime.now(timezone.utc)
                    
                    Wave1QueueManager.mark_completed(session, job)
                    session.commit()
                    
                except ValueError as ve:
                    Wave1QueueManager.mark_failed(session, job, f"REJECTED: {ve}")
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

def run_p10_soak_test():
    print("--- IGTR WAVE 1 P10: LONG RUN DURABILITY SOAK TEST ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # P10 Setup
        prod = session.query(SetupProduct).filter_by(ticker_base="SOAK_TEST").first()
        if not prod:
            prod = SetupProduct(ticker_base="SOAK_TEST")
            session.add(prod)
            
        stype = session.query(SetupType).filter_by(logical_name="SMA P10 Soak").first()
        if not stype:
            stype = SetupType(product_id=prod.product_id, logical_name="SMA P10 Soak")
            session.add(stype)
            
        inst = session.query(SetupInstance).filter_by(type_id=stype.type_id).first()
        if not inst:
            inst = SetupInstance(type_id=stype.type_id)
            session.add(inst)
            
        parent_ver = session.query(SetupVersion).filter_by(instance_id=inst.instance_id).first()
        if not parent_ver:
            parent_ver = SetupVersion(instance_id=inst.instance_id, parameters_jsonb={"fast_sma": 10, "slow_sma": 50}, status=SetupState.FROZEN)
            session.add(parent_ver)
            
        # P10 permite um Budget Gigante para aguentar o Soak Test (1000 Mutações)
        policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst.instance_id).first()
        if not policy:
            policy = SetupSearchPolicy(instance_id=inst.instance_id, mutation_budget=1500, compute_budget=1500, stopping_criteria="Target Sharpe >= 2.0")
            b1 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="fast_sma", min_value=5.0, max_value=25.0, step_size=1.0)
            b2 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="slow_sma", min_value=30.0, max_value=100.0, step_size=5.0)
            session.add_all([policy, b1, b2])

        session.commit()
        
        # Injetar 1000 Jobs na fila (10 ativos x 100 mutações)
        assets = [f"ASSET_P10_{i}" for i in range(1, 11)]
        jobs_injected = 0
        for asset in assets:
            for i in range(100):
                Wave1QueueManager.enqueue_job(session, target_instance_id=inst.instance_id, correlation_id=asset)
                jobs_injected += 1
                if jobs_injected % 100 == 0:
                    session.commit()
                    print(f"[+] {jobs_injected} Jobs inseridos na fila...")
        session.commit()
        print(f"[+] 1000 Jobs inseridos na fila. Iniciando Burn Test...")

    # Spawn 5 Workers, each doing up to 250 iterations
    workers = []
    start_time = time.time()
    
    for i in range(5):
        w = threading.Thread(target=p10_worker_process, args=(f"Worker-{i+1}", 250))
        w.start()
        workers.append(w)
        
    for w in workers:
        w.join()
        
    duration = time.time() - start_time
    print(f"[+] Soak Test Finalizado em {duration:.2f} segundos.")
    
    # Verificar Resultados Finais de Durabilidade
    with db.get_session() as session:
        completed = session.query(SetupMutationJob).filter_by(status="COMPLETED").count()
        dlq = session.query(SetupMutationJob).filter_by(status="DEAD_LETTER").count()
        queued = session.query(SetupMutationJob).filter_by(status="QUEUED").count()
        
        total_mutations = session.query(SetupExperiment).count()
        
        last_snap = session.query(SystemHealthSnapshot).order_by(SystemHealthSnapshot.recorded_at.desc()).first()
        score = last_snap.global_health_score if last_snap else "UNKNOWN"
        
        breakers = session.query(SetupCircuitBreakerEvent).all()
        
        print("\n=== P10 SOAK TEST & DURABILITY METRICS ===")
        print(f"Jobs Remaining: COMPLETED={completed} | DLQ={dlq} | QUEUED={queued}")
        print(f"Total Mutations Attemped: {total_mutations}")
        print(f"Global Health Score: {score}")
        print(f"Garbage Collection Effect: COMPLETED + DLQ should be less than 1000 due to GC pruning!")

if __name__ == "__main__":
    run_p10_soak_test()
