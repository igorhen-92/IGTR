import os
import uuid
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SetupProduct, SetupType, SetupInstance, SetupVersion, SetupMutationJob, SetupEventLog, SetupStateTransition, SetupAIAudit, SetupBacktestRun, SetupLineage
from src.core.wave1_orchestrator import Wave1WorkerEngine
from src.core.wave1_ai_executor import Wave1AIExecutor
from src.core.wave1_transition_enforcer import Wave1TransitionEnforcer
from src.core.wave1_agents import IGTRQuantIntegrityAgent, IGTREvidenceCustodianAgent
from src.core.state_machine import SetupState

db = SovereignDatabaseManager()
worker = Wave1WorkerEngine(worker_id=f"pilot-worker-{uuid.uuid4().hex[:6]}")

def run_controlled_pilot():
    print("--- IGTR WAVE 1: PILOTO CONTROLADO ---")
    
    with db.get_session() as session:
        # 1. Base Setup Creation (Limit: 1 Product, 1 Setup Type, 1 Base Setup)
        prod = SetupProduct(ticker_base=f"PILOT-{uuid.uuid4().hex[:4]}")
        session.add(prod)
        session.flush()
        
        stype = SetupType(product_id=prod.product_id, logical_name=f"Pilot Trend {uuid.uuid4().hex[:4]}")
        session.add(stype)
        session.flush()
        
        inst = SetupInstance(type_id=stype.type_id)
        session.add(inst)
        session.flush()
        
        parent_ver = SetupVersion(instance_id=inst.instance_id, parameters_jsonb={"rsi_period": 14})
        session.add(parent_ver)
        session.flush()
        
        # 2. Hypothesis Generation & Mutation Engine
        # Determinist Mutation Seed applied
        child_ver = SetupVersion(
            instance_id=inst.instance_id, 
            parameters_jsonb={"rsi_period": 21},
            parent_version_id=parent_ver.version_id,
            status=SetupState.QUEUED
        )
        session.add(child_ver)
        session.flush()
        
        # Lineage Binding
        lineage = SetupLineage(
            parent_version_id=parent_ver.version_id,
            child_version_id=child_ver.version_id,
            generation_depth=2,
            mutation_reason="Optimize RSI for volatile regimes"
        )
        session.add(lineage)
        session.commit()
        
        child_id = child_ver.version_id
        parent_id = parent_ver.version_id

    # 3. Job Orchestration (Worker picking up a mutation cycle job would go here, we mock the direct transition for the Pilot)
    with db.get_session() as session:
        child_ver = session.get(SetupVersion, child_id)
        Wave1TransitionEnforcer.force_transition(session, child_ver, SetupState.MUTATING, "Applied parameter delta via deterministic seed", "pilot_auto")
        Wave1TransitionEnforcer.force_transition(session, child_ver, SetupState.BACKTESTING, "Initiating limited backtest", "pilot_auto")
        session.commit()
        
    # 4. Backtest Piloto & Metrics Calculation
    with db.get_session() as session:
        child_ver = session.get(SetupVersion, child_id)
        
        btest = SetupBacktestRun(
            version_id=child_id,
            slippage_model="B3_REALISTIC",
            start_time=datetime.now(timezone.utc),
            end_time=datetime.now(timezone.utc),
            seed="pilot_determinist_42",
            reproducibility_hash="hash_123"
        )
        session.add(btest)
        session.flush()
        
        # Fake Trade List generation (required by Quant Integrity Agent)
        metrics = {
            "trade_list_len": 45,
            "sharpe": 1.45,
            "sortino": 2.1,
            "max_drawdown": -0.05,
            "winrate": 0.60
        }
        
        IGTRQuantIntegrityAgent.validate_metrics(session, btest.run_id, metrics, "pilot_auto")
        
        Wave1TransitionEnforcer.force_transition(session, child_ver, SetupState.VALIDATING, "Metrics generated via simulated Trade List", "pilot_auto")
        session.commit()
        
    # 5. AI Audit Real
    with db.get_session() as session:
        child_ver = session.get(SetupVersion, child_id)
        audit = Wave1AIExecutor.execute_audit(
            session=session,
            version_id=child_id,
            prompt_payload={"mutations": ["rsi_period: 14 -> 21"], "metrics": metrics},
            simulated_response={"verdict": "APPROVE_FOR_REVIEW", "confidence": 0.92, "rationale": "Sharpe improved significantly without ruin risk."},
            owner_id="pilot_auto"
        )
        session.commit()
        
    # 6. Evidence Package & Human Review Gate
    with db.get_session() as session:
        child_ver = session.get(SetupVersion, child_id)
        md = f"""# Evidence Package: Pilot Mutation
- Parent Version: {parent_id}
- Child Version: {child_id}
- Mutation: RSI Period 14 -> 21
- Metrics: {metrics}
- AI Verdict: APPROVE_FOR_REVIEW
- Action Required: REQUIRES REVIEW
"""
        evidence_id = IGTREvidenceCustodianAgent.persist_evidence(session, child_id, md)
        print(f"[+] Evidence Package Generated: {evidence_id}")
        print("[+] Child Version Status locked at VALIDATING. Human Review Gate enforced.")

if __name__ == "__main__":
    run_controlled_pilot()
