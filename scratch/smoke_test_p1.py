import os
from dotenv import load_dotenv
load_dotenv()

import uuid
from datetime import datetime, timezone
from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SetupProduct, SetupType, SetupInstance, SetupVersion, SetupMutationJob, SetupEventLog, SetupStateTransition, SetupAIAudit
from src.core.wave1_orchestrator import Wave1WorkerEngine
from src.core.wave1_ai_executor import Wave1AIExecutor
from src.core.wave1_transition_enforcer import Wave1TransitionEnforcer
from src.core.state_machine import SetupState

db = SovereignDatabaseManager()
worker = Wave1WorkerEngine(worker_id=f"smoke-worker-{uuid.uuid4().hex[:6]}")

print("--- SMOKE TEST P1: ORCHESTRATION & AI ---")

with db.get_session() as session:
    # 1. Create base entities
    prod = SetupProduct(ticker_base=f"SMOKE-{uuid.uuid4().hex[:4]}")
    session.add(prod)
    session.flush()
    
    stype = SetupType(product_id=prod.product_id, logical_name=f"Smoke Trend {uuid.uuid4().hex[:4]}")
    session.add(stype)
    session.flush()
    
    inst = SetupInstance(type_id=stype.type_id)
    session.add(inst)
    session.flush()
    
    ver = SetupVersion(instance_id=inst.instance_id, parameters_jsonb={"test": 1})
    session.add(ver)
    session.flush()
    
    # 2. Queue Job (Idempotency check)
    job = SetupMutationJob(
        target_instance_id=inst.instance_id,
        idempotency_key=f"smoke-mut-{uuid.uuid4()}",
        correlation_id=f"corr-{uuid.uuid4()}"
    )
    session.add(job)
    session.commit()
    print(f"[+] Job Queued: {job.job_id}")

    job_id_saved = job.job_id
    ver_id_saved = ver.version_id

# 3. Worker Pickup (Row-Level Lock)
job_run = worker.pickup_job()
if job_run:
    print(f"[+] Worker Picked Up Job: {job_run.job_id} | Locked By: {job_run.locked_by}")
    
    with db.get_session() as session:
        # Simulate AI Audit
        ver_obj = session.get(SetupVersion, ver_id_saved)
        audit = Wave1AIExecutor.execute_audit(
            session=session,
            version_id=ver_obj.version_id,
            prompt_payload={"mutations": ["add filter"]},
            simulated_response={"verdict": "APPROVE_FOR_REVIEW", "confidence": 0.99, "rationale": "Smoke tested AI layer"},
            owner_id="smoke_tester"
        )
        print(f"[+] AI Audit Generated: {audit.audit_id} | Verdict: {audit.verdict}")
        
        # Transition State (Follow legal path)
        Wave1TransitionEnforcer.force_transition(session, ver_obj, SetupState.QUEUED, "Queued for execution", "smoke_tester")
        Wave1TransitionEnforcer.force_transition(session, ver_obj, SetupState.MUTATING, "Mutating setup", "smoke_tester")
        Wave1TransitionEnforcer.force_transition(session, ver_obj, SetupState.BACKTESTING, "Running backtest", "smoke_tester")
        Wave1TransitionEnforcer.force_transition(session, ver_obj, SetupState.VALIDATING, "Validating results", "smoke_tester")
        
        print(f"[+] Transition Enforced. New State: {ver_obj.status}")
        session.commit()
        
    # Mark job complete
    worker.mark_job_completed(job_run.job_id)
    print(f"[+] Job {job_run.job_id} marked as COMPLETED.")
    
    # Verify Event Bus
    with db.get_session() as session:
        events = session.query(SetupEventLog).filter_by(correlation_id=job_run.correlation_id).all()
        print(f"[+] Event Bus Persisted {len(events)} events for this job:")
        for e in events:
            print(f"    - {e.event_type} @ {e.timestamp}")
else:
    print("[-] Worker failed to pickup job.")
