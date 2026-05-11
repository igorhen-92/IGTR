import os
import uuid
import time
import threading
import traceback
from datetime import datetime, timezone

from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import (
    SetupProduct, SetupType, SetupInstance, SetupVersion, 
    SetupSearchPolicy, SetupParameterBound, SetupMutationJob
)
from src.core.state_machine import SetupState
from src.core.wave1_queue import Wave1QueueManager
from src.core.wave1_mutation_engine import Wave1MutationEngine
from src.core.wave1_backtester import Wave1BacktestEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent, IGTREvidenceCustodianAgent

def worker_process(worker_name: str, max_iterations: int = 5):
    """Simula um worker isolado processando a Queue Concorrente."""
    db = SovereignDatabaseManager()
    
    for i in range(max_iterations):
        try:
            with db.get_session() as session:
                # 1. Pickup Job com SKIP LOCKED
                job = Wave1QueueManager.pickup_job(session, worker_name)
                
                if not job:
                    print(f"[{worker_name}] Nenhum job disponível. Aguardando...")
                    time.sleep(2)
                    continue
                    
                print(f"[{worker_name}] Inciando Job {job.job_id} (Asset: {job.correlation_id})")
                
                # Fetch Instance and Context
                inst_id = job.target_instance_id
                parent_ver = session.query(SetupVersion).filter_by(instance_id=inst_id).first()
                policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst_id).first()
                
                # Para o Piloto P6, simulamos o AI enviando uma mutação "safe"
                # Usaremos um "aleatório" controlado ou pseudo-dinâmico
                import random
                proposed_fast = float(random.randint(5, 15))
                proposed_slow = float(random.randint(35, 60))
                
                try:
                    # Se falhar (Bounds/Budget), gera ValueError/RuntimeError
                    exp = Wave1MutationEngine.propose_and_lock_mutation(
                        session=session,
                        parent_version=parent_ver,
                        policy=policy,
                        ai_rationale=f"P6 Worker {worker_name} experiment.",
                        proposed_delta={"fast_sma": proposed_fast, "slow_sma": proposed_slow}
                    )
                    
                    # Backtest Vectorizado Real (Simulando)
                    print(f"[{worker_name}] Backtesting {job.correlation_id} (Fast:{proposed_fast}, Slow:{proposed_slow})")
                    # Para não carregar todos os dataframes concorrentemente (que pode dar OOM na Render free tier), 
                    # faremos um sleep leve para simular o engine, já que provamos o engine real no P4.
                    time.sleep(2)
                    
                    # Fake metrics to test Leaderboard Governance
                    metrics = {"winrate": random.uniform(0.3, 0.6), "profit_factor": random.uniform(0.8, 1.5), "sharpe": random.uniform(-0.5, 1.2)}
                    leaderboard_status = IGTRQuantIntegrityAgent.evaluate_for_promotion(metrics)
                    
                    exp.result_status = leaderboard_status
                    exp.finished_at = datetime.now(timezone.utc)
                    
                    # Evidence
                    evidence_id = IGTREvidenceCustodianAgent.persist_evidence(
                        session, parent_ver.version_id, f"# Evidence P6 Worker {worker_name}\nJob: {job.job_id}"
                    )
                    exp.evidence_ref = evidence_id
                    
                    Wave1QueueManager.mark_completed(session, job)
                    session.commit()
                    print(f"[{worker_name}] Job {job.job_id} CONCLUIDO com SUCESSO. Exp Status: {leaderboard_status}")
                    
                except ValueError as ve:
                    # Falha Lógica (Bounds)
                    Wave1QueueManager.mark_failed(session, job, str(ve))
                    session.commit()
                    print(f"[{worker_name}] Job {job.job_id} FALHOU (Logica): {ve}")
                except Exception as e:
                    # Crashing
                    Wave1QueueManager.mark_failed(session, job, str(e))
                    session.commit()
                    print(f"[{worker_name}] Job {job.job_id} CRASHOU: {e}")
                    
        except Exception as e:
            print(f"[{worker_name}] Fatal Error na transação principal: {e}")
            traceback.print_exc()

def run_p6_pilot():
    print("--- IGTR WAVE 1 P6: QUEUE ORCHESTRATION & CONCURRENCY ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # Seed 1 Setup Básico
        prod = session.query(SetupProduct).filter_by(ticker_base="CONCURRENCY_TEST").first()
        if not prod:
            prod = SetupProduct(ticker_base="CONCURRENCY_TEST")
            session.add(prod)
            
        stype = session.query(SetupType).filter_by(logical_name="SMA P6").first()
        if not stype:
            stype = SetupType(product_id=prod.product_id, logical_name="SMA P6")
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
            policy = SetupSearchPolicy(instance_id=inst.instance_id, mutation_budget=10, compute_budget=10, stopping_criteria="Target Sharpe >= 2.0")
            b1 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="fast_sma", min_value=5.0, max_value=25.0, step_size=1.0)
            b2 = SetupParameterBound(instance_id=inst.instance_id, parameter_name="slow_sma", min_value=30.0, max_value=100.0, step_size=5.0)
            session.add_all([policy, b1, b2])

        session.commit()
        
        # Injetar 6 Jobs na fila para 3 ativos
        for asset in ["PETR4", "VALE3", "ITUB4"]:
            for i in range(2):
                Wave1QueueManager.enqueue_job(session, target_instance_id=inst.instance_id, correlation_id=asset)
        session.commit()
        print(f"[+] 6 Jobs inseridos na fila para Concorrência.")

    # Spawn 2 Workers
    w1 = threading.Thread(target=worker_process, args=("Worker-Alpha", 6))
    w2 = threading.Thread(target=worker_process, args=("Worker-Beta", 6))
    
    w1.start()
    w2.start()
    
    w1.join()
    w2.join()
    
    print("[+] Concorrência Finalizada.")
    
    # Verificar resultados na fila
    with db.get_session() as session:
        completed = session.query(SetupMutationJob).filter_by(status="COMPLETED").count()
        failed = session.query(SetupMutationJob).filter_by(status="FAILED").count()
        queued = session.query(SetupMutationJob).filter_by(status="QUEUED").count()
        dlq = session.query(SetupMutationJob).filter_by(status="DEAD_LETTER").count()
        print(f"[!] Status Final da Queue -> COMPLETED: {completed}, FAILED: {failed}, QUEUED: {queued}, DLQ: {dlq}")

if __name__ == "__main__":
    run_p6_pilot()
