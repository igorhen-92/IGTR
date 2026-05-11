import os
import time
import threading
import traceback
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import (
    SetupProduct, SetupType, SetupInstance, SetupVersion, 
    SetupSearchPolicy, SetupParameterBound, SetupMutationJob
)
from src.core.state_machine import SetupState
from src.core.wave1_queue import Wave1QueueManager
from src.core.wave1_mutation_engine import Wave1MutationEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent, IGTREvidenceCustodianAgent, IGTRAIAgent

def worker_process(worker_name: str, max_iterations: int = 5):
    """Simula um worker isolado processando a Queue com LLM VIVO."""
    db = SovereignDatabaseManager()
    
    for i in range(max_iterations):
        try:
            with db.get_session() as session:
                job = Wave1QueueManager.pickup_job(session, worker_name)
                if not job:
                    print(f"[{worker_name}] Nenhum job disponível. Aguardando...")
                    time.sleep(2)
                    continue
                    
                print(f"[{worker_name}] Iniciando Job {job.job_id} (Asset: {job.correlation_id}) com LLM Vivo")
                
                inst_id = job.target_instance_id
                parent_ver = session.query(SetupVersion).filter_by(instance_id=inst_id).first()
                policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst_id).first()
                
                current_metrics = {"winrate": 0.35, "profit_factor": 0.9, "sharpe": -0.1} # Fake baseline
                
                try:
                    # [LIVE LLM INFERENCE]
                    print(f"[{worker_name}] Contatando Gemini-2.5-Flash...")
                    llm_json, llm_log_id = IGTRAIAgent.generate_mutation_hypothesis(session, inst_id, current_metrics)
                    
                    rationale = llm_json.get("rationale", "No rationale provided by LLM.")
                    proposed_delta = llm_json.get("proposed_delta", {})
                    
                    print(f"[{worker_name}] LLM Respondeu (Latency: {llm_log_id}). Delta: {proposed_delta}")
                    
                    # [MUTATION ENGINE ENFORCEMENT]
                    exp = Wave1MutationEngine.propose_and_lock_mutation(
                        session=session,
                        parent_version=parent_ver,
                        policy=policy,
                        ai_rationale=rationale,
                        proposed_delta=proposed_delta
                    )
                    
                    # Backtest Vectorizado (Simulado para não estourar OOM)
                    time.sleep(2)
                    
                    leaderboard_status = IGTRQuantIntegrityAgent.evaluate_for_promotion({"winrate": 0.5, "sharpe": 1.1})
                    exp.result_status = leaderboard_status
                    exp.finished_at = datetime.now(timezone.utc)
                    
                    evidence_id = IGTREvidenceCustodianAgent.persist_evidence(
                        session, parent_ver.version_id, f"# Evidence P7\nWorker: {worker_name}\nJob: {job.job_id}\nLLM Request: {llm_log_id}\nRationale: {rationale}"
                    )
                    exp.evidence_ref = evidence_id
                    
                    Wave1QueueManager.mark_completed(session, job)
                    session.commit()
                    print(f"[{worker_name}] Job {job.job_id} CONCLUIDO (LLM Validado). Status: {leaderboard_status}")
                    
                except ValueError as ve:
                    # Hallucination / Bounds Rejection
                    print(f"[{worker_name}] HALLUCINATION/BOUNDS DETECTADO: {ve}")
                    Wave1QueueManager.mark_failed(session, job, f"HALLUCINATION_REJECTED: {ve}")
                    session.commit()
                except RuntimeError as re:
                    # Budget/LLM API Error
                    print(f"[{worker_name}] RUNTIME ERRO (Budget/API): {re}")
                    Wave1QueueManager.mark_failed(session, job, str(re))
                    session.commit()
                except Exception as e:
                    # Crashing
                    Wave1QueueManager.mark_failed(session, job, str(e))
                    session.commit()
                    print(f"[{worker_name}] CRASHOU: {e}")
                    
        except Exception as e:
            print(f"[{worker_name}] Fatal Error: {e}")
            traceback.print_exc()

def run_p7_pilot():
    print("--- IGTR WAVE 1 P7: LIVE LLM INTEGRATION ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # P7 Setup
        prod = session.query(SetupProduct).filter_by(ticker_base="LLM_TEST").first()
        if not prod:
            prod = SetupProduct(ticker_base="LLM_TEST")
            session.add(prod)
            
        stype = session.query(SetupType).filter_by(logical_name="SMA P7 LLM").first()
        if not stype:
            stype = SetupType(product_id=prod.product_id, logical_name="SMA P7 LLM")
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
        print(f"[+] 6 Jobs inseridos na fila para Consumo de LLM.")

    # Spawn 2 Workers
    w1 = threading.Thread(target=worker_process, args=("Worker-Alpha", 6))
    w2 = threading.Thread(target=worker_process, args=("Worker-Beta", 6))
    
    w1.start()
    w2.start()
    
    w1.join()
    w2.join()
    
    print("[+] Concorrência LLM Finalizada.")
    
    # Verificar resultados na fila
    with db.get_session() as session:
        completed = session.query(SetupMutationJob).filter_by(status="COMPLETED").count()
        failed = session.query(SetupMutationJob).filter_by(status="FAILED").count()
        queued = session.query(SetupMutationJob).filter_by(status="QUEUED").count()
        dlq = session.query(SetupMutationJob).filter_by(status="DEAD_LETTER").count()
        print(f"[!] Status Final da Queue -> COMPLETED: {completed}, FAILED: {failed}, QUEUED: {queued}, DLQ: {dlq}")

if __name__ == "__main__":
    run_p7_pilot()
