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
    SystemHealthSnapshot, SetupCircuitBreakerEvent, SetupExperiment
)
from src.core.state_machine import SetupState
from src.core.wave1_queue import Wave1QueueManager
from src.core.wave1_mutation_engine import Wave1MutationEngine
from src.core.wave1_health import Wave1CircuitBreaker

def p9_worker_process(worker_name: str, max_iterations: int = 15):
    """Worker avaliando Duplicate Collapse e Economic Breakers."""
    db = SovereignDatabaseManager()
    
    for i in range(max_iterations):
        try:
            with db.get_session() as session:
                global_status = Wave1CircuitBreaker.check_global_health(session)
                session.commit()
            
            with db.get_session() as session:
                job = Wave1QueueManager.pickup_job(session, worker_name)
                if not job:
                    print(f"[{worker_name}] Nenhum job disponível ou Fila Throttled. (Global Status: {global_status})")
                    time.sleep(2)
                    continue
                    
                print(f"[{worker_name}] Iniciando Job {job.job_id} (Asset: {job.correlation_id})")
                
                inst_id = job.target_instance_id
                parent_ver = session.query(SetupVersion).filter_by(instance_id=inst_id).first()
                policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst_id).first()
                
                try:
                    # Simulando o LLM: Para testar DUPLICATE COLLAPSE, faremos o worker forçar o mesmo delta 50% das vezes
                    if random.random() < 0.5:
                        proposed_delta = {"fast_sma": 10.0, "slow_sma": 50.0} # Duplicate fixo
                        rationale = "Simulating redundant exploration"
                    else:
                        proposed_delta = {"fast_sma": float(random.randint(5, 25)), "slow_sma": float(random.randint(30, 100))}
                        rationale = "Simulating novel exploration"
                    
                    exp = Wave1MutationEngine.propose_and_lock_mutation(
                        session=session,
                        parent_version=parent_ver,
                        policy=policy,
                        ai_rationale=rationale,
                        proposed_delta=proposed_delta
                    )
                    
                    # Backtest Vectorizado (Simulado)
                    time.sleep(0.5)
                    
                    # [P9 STATISTICAL REALITY FILTERS]
                    from src.core.wave1_agents import IGTRQuantIntegrityAgent
                    # Simulando as métricas de volta
                    if random.random() < 0.3:
                        metrics = {"winrate": 0.5, "sharpe": 2.5, "max_drawdown": 0.6} # High Sharpe, DD Alto -> ROBUSTNESS_REJECTED
                    else:
                        metrics = {"winrate": 0.5, "sharpe": 1.5, "max_drawdown": 0.2} # CANDIDATE
                        
                    leaderboard_status = IGTRQuantIntegrityAgent.evaluate_for_promotion(metrics)
                    exp.result_status = leaderboard_status
                    exp.finished_at = datetime.now(timezone.utc)
                    
                    Wave1QueueManager.mark_completed(session, job)
                    session.commit()
                    print(f"[{worker_name}] Job {job.job_id} CONCLUIDO. Status Final: {leaderboard_status}")
                    
                except ValueError as ve:
                    # Pode ser DUPLICATE COLLAPSE ou HALLUCINATION
                    Wave1QueueManager.mark_failed(session, job, f"REJECTED: {ve}")
                    session.commit()
                    print(f"[{worker_name}] 🚫 {ve}")
                except RuntimeError as re:
                    Wave1QueueManager.mark_failed(session, job, str(re))
                    session.commit()
                    print(f"[{worker_name}] ❌ Runtime Erro: {re}")
                except Exception as e:
                    Wave1QueueManager.mark_failed(session, job, str(e))
                    session.commit()
                    
        except Exception as e:
            print(f"[{worker_name}] Fatal Error: {e}")
            break

def run_p9_pilot():
    print("--- IGTR WAVE 1 P9: ECONOMIC SCALE & SEARCH EFFICIENCY ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # P9 Setup
        prod = session.query(SetupProduct).filter_by(ticker_base="EFFICIENCY_TEST").first()
        if not prod:
            prod = SetupProduct(ticker_base="EFFICIENCY_TEST")
            session.add(prod)
            
        stype = session.query(SetupType).filter_by(logical_name="SMA P9 ROI").first()
        if not stype:
            stype = SetupType(product_id=prod.product_id, logical_name="SMA P9 ROI")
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
            policy = SetupSearchPolicy(instance_id=inst.instance_id, mutation_budget=100, compute_budget=100, stopping_criteria="Target Sharpe >= 2.0")
            b1 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="fast_sma", min_value=5.0, max_value=25.0, step_size=1.0)
            b2 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="slow_sma", min_value=30.0, max_value=100.0, step_size=5.0)
            session.add_all([policy, b1, b2])

        session.commit()
        
        # Injetar 50 Jobs na fila para 10 ativos (5 mutações cada)
        assets = [f"ASSET_P9_{i}" for i in range(1, 11)]
        for asset in assets:
            for i in range(5):
                Wave1QueueManager.enqueue_job(session, target_instance_id=inst.instance_id, correlation_id=asset)
        session.commit()
        print(f"[+] 50 Jobs inseridos na fila para Teste de Eficiência Econômica.")

    # Spawn 5 Workers
    workers = []
    for i in range(5):
        w = threading.Thread(target=p9_worker_process, args=(f"Worker-{i+1}", 15))
        w.start()
        workers.append(w)
        
    for w in workers:
        w.join()
    
    print("[+] Concorrência Econômica Finalizada.")
    
    # Verificar Resultados de Eficiência
    with db.get_session() as session:
        completed = session.query(SetupMutationJob).filter_by(status="COMPLETED").count()
        dlq = session.query(SetupMutationJob).filter_by(status="DEAD_LETTER").count()
        
        total_mutations = session.query(SetupExperiment).count()
        duplicate_blocks = session.query(SetupExperiment).filter(SetupExperiment.hypothesis_rationale.like("%[DUPLICATED_MUTATION]%")).count()
        robustness_rejections = session.query(SetupExperiment).filter_by(result_status="ROBUSTNESS_REJECTED").count()
        candidates = session.query(SetupExperiment).filter_by(result_status="CANDIDATE_FOR_REVIEW").count()
        
        last_snap = session.query(SystemHealthSnapshot).order_by(SystemHealthSnapshot.recorded_at.desc()).first()
        score = last_snap.global_health_score if last_snap else "UNKNOWN"
        cost = last_snap.vitals_jsonb.get("total_ai_cost", 0) if last_snap and last_snap.vitals_jsonb else 0
        
        breakers = session.query(SetupCircuitBreakerEvent).all()
        
        print("\n=== P9 SEARCH ROI & ECONOMIC METRICS ===")
        print(f"Jobs Completed: {completed} | DLQ: {dlq}")
        print(f"Total Mutations Attemped: {total_mutations}")
        print(f"Duplicate Collapses (Blocked Brute Force): {duplicate_blocks}")
        print(f"Robustness Rejections (P-Hacking): {robustness_rejections}")
        print(f"Valid Candidates for Review: {candidates}")
        print(f"Global Health Score: {score}")
        print(f"Total AI Cost Burned: ${cost:.5f}")
        for b in breakers:
            print(f" - BREAKER TRIPPED: {b.breaker_name} ({b.status}) at {b.tripped_at} - Val: {b.current_value}")

if __name__ == "__main__":
    run_p9_pilot()
