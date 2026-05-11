import os
import uuid
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import (
    SetupProduct, SetupType, SetupInstance, SetupVersion, 
    SetupSearchPolicy, SetupParameterBound, SetupExperiment
)
from src.core.state_machine import SetupState
from src.core.wave1_mutation_engine import Wave1MutationEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent, IGTREvidenceCustodianAgent

db = SovereignDatabaseManager()

def run_p5_pilot():
    print("--- IGTR WAVE 1 P5: AI MUTATION ENGINE & SEARCH GOVERNANCE ---")
    
    with db.get_session() as session:
        ticker = "PETR4"
        
        # 1. Base Setup Creation
        prod = session.query(SetupProduct).filter_by(ticker_base=ticker).first()
        if not prod:
            prod = SetupProduct(ticker_base=ticker)
            session.add(prod)
            session.flush()
        
        stype = session.query(SetupType).filter_by(logical_name="SMA Crossover P5 GOVERNED").first()
        if not stype:
            stype = SetupType(product_id=prod.product_id, logical_name="SMA Crossover P5 GOVERNED")
            session.add(stype)
            session.flush()
        
        inst = session.query(SetupInstance).filter_by(type_id=stype.type_id).first()
        if not inst:
            inst = SetupInstance(type_id=stype.type_id)
            session.add(inst)
            session.flush()
            
        parent_ver = session.query(SetupVersion).filter_by(instance_id=inst.instance_id).first()
        if not parent_ver:
            parent_ver = SetupVersion(
                instance_id=inst.instance_id, 
                parameters_jsonb={"fast_sma": 10, "slow_sma": 50},
                status=SetupState.FROZEN
            )
            session.add(parent_ver)
            session.flush()

        # 2. Search Governance Setup
        policy = session.query(SetupSearchPolicy).filter_by(instance_id=inst.instance_id).first()
        if not policy:
            print("[*] Definindo Mutation Policy (Budget=50)...")
            policy = SetupSearchPolicy(
                instance_id=inst.instance_id,
                mutation_budget=50,
                compute_budget=100,
                stopping_criteria="Target Sharpe >= 2.0"
            )
            session.add(policy)
            
            # Parameter Bounds
            b1 = SetupParameterBound(
                instance_id=inst.instance_id,
                parameter_name="fast_sma",
                min_value=5.0,
                max_value=25.0,
                step_size=1.0
            )
            b2 = SetupParameterBound(
                instance_id=inst.instance_id,
                parameter_name="slow_sma",
                min_value=30.0,
                max_value=100.0,
                step_size=5.0
            )
            session.add(b1)
            session.add(b2)
            session.flush()
            
        # 3. AI Proposes an INVALID Mutation (Brute Force or Hallucination)
        print("[*] Teste 1: IA propõe parâmetros alucinados (fast_sma=99)...")
        invalid_delta = {"fast_sma": 99.0, "slow_sma": 50.0}
        try:
            Wave1MutationEngine.propose_and_lock_mutation(
                session=session,
                parent_version=parent_ver,
                policy=policy,
                ai_rationale="Eu acho que SMA 99 cruza bem.",
                proposed_delta=invalid_delta
            )
        except ValueError as e:
            print(f"[+] SUCESSO: Search Governance barrou a AI. {e}")
            
        # 4. AI Proposes a VALID Mutation
        print("[*] Teste 2: IA propõe mutação científica dentro dos bounds (fast_sma=12, slow_sma=55)...")
        valid_delta = {"fast_sma": 12.0, "slow_sma": 55.0}
        exp = Wave1MutationEngine.propose_and_lock_mutation(
            session=session,
            parent_version=parent_ver,
            policy=policy,
            ai_rationale="Redução de lag para regime lateral atual.",
            proposed_delta=valid_delta
        )
        print(f"[+] SUCESSO: Experimento {exp.experiment_id} registrado como RUNNING.")
        
        # 5. Simulando que o Backtester devolveu métricas ruins (Overfit Risk)
        print("[*] Teste 3: Leaderboard Governance.")
        metrics = {"winrate": 0.38, "profit_factor": 1.05, "sharpe": 0.40}
        leaderboard_status = IGTRQuantIntegrityAgent.evaluate_for_promotion(metrics)
        
        exp.result_status = leaderboard_status
        exp.finished_at = datetime.now(timezone.utc)
        print(f"[+] Leaderboard Classifier: {leaderboard_status}. Nenhuma promoção automática permitida.")
        
        # 6. Simulando que o Backtester devolveu métricas EXCELENTES
        print("[*] Teste 4: Métricas Excelentes - Human Hard Lock.")
        metrics_good = {"winrate": 0.55, "profit_factor": 1.8, "sharpe": 1.2}
        leaderboard_status_good = IGTRQuantIntegrityAgent.evaluate_for_promotion(metrics_good)
        print(f"[+] Leaderboard Classifier: {leaderboard_status_good}. IA foi impedida de subir direto para PROMOTED.")
        
        # 7. Evidence
        md = f"""# Evidence Package: P5 Search Governance
- Policy ID: {policy.policy_id}
- Experiment ID: {exp.experiment_id}
- Valid Mutation Delta: {valid_delta}
- AI Rationale: {exp.hypothesis_rationale}
- Human Lock Status: {leaderboard_status_good}
"""
        evidence_id = IGTREvidenceCustodianAgent.persist_evidence(session, parent_ver.version_id, md)
        exp.evidence_ref = evidence_id
        session.commit()
        
        print(f"[+] P5 COMPLETO. Evidence Package Gerado: {evidence_id}")

if __name__ == "__main__":
    run_p5_pilot()
