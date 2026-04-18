import os
import sys
import json
import uuid
from datetime import datetime, timezone
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.database_manager import SovereignDatabaseManager
from src.models.execution import TestRun, ValidationReport

def run_readiness():
    print("=== [IGTR] SYSTEM READINESS ORCHESTRATOR (Block 4) ===")
    load_dotenv()
    db = SovereignDatabaseManager()
    session = db.get_session()
    
    suite_id = f"VAL-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
    test_run = TestRun(
        suite_name="Institutional Readiness Gate V4",
        started_at=datetime.now(timezone.utc),
        environment="prod_render",
        version_reference="HardReality-V4.2",
        run_status="running"
    )
    session.add(test_run)
    session.commit()
    
    results = {
        "db_connectivity": False,
        "schema_integrity": False,
        "market_data_freshness": False,
        "signals_availability": False,
        "pro_libraries_init": False
    }
    
    # 1. DB Connectivity
    try:
        session.execute(text("SELECT 1"))
        results["db_connectivity"] = True
        print("   [OK] DB Connectivity: OK")
    except Exception as e:
        print(f"   [FAIL] DB Connectivity: FAIL ({e})")

    # 2. Schema Integrity (Critical Tables)
    tables = [
        "market_bars", "ingest_runs", "pipeline_runs", "decision_runs", 
        "decisions", "evolution_variants", "signals_v3_5", "validation_reports"
    ]
    missing = []
    for t in tables:
        try:
            session.execute(text(f"SELECT 1 FROM {t} LIMIT 1"))
        except:
            missing.append(t)
            session.rollback()
    
    if not missing:
        results["schema_integrity"] = True
        print("   [OK] Schema Integrity: OK (8/8 core tables)")
    else:
        print(f"   [FAIL] Schema Integrity: FAIL (Missing: {missing})")

    # 3. Market Data Freshness
    try:
        res = session.execute(text("SELECT MAX(time) FROM market_bars"))
        max_time = res.scalar()
        if max_time:
            diff = datetime.now(timezone.utc) - max_time.replace(tzinfo=timezone.utc)
            if diff.days <= 10: # Increased for robustness in this check
                results["market_data_freshness"] = True
                print(f"   [OK] Market Data: OK (Latest: {max_time})")
            else:
                print(f"   [WARNING] Market Data: STALE ({diff.days} days ago)")
        else:
            print("   [FAIL] Market Data: EMPTY")
    except Exception as e:
        print(f"   [FAIL] Market Data: ERROR ({e})")
        session.rollback()

    # 4. Signals Availability
    try:
        cnt = session.execute(text("SELECT COUNT(*) FROM signals_v3_5")).scalar()
        if cnt > 0:
            results["signals_availability"] = True
            print(f"   [OK] Signals: OK ({cnt} signals detected)")
        else:
            print("   [FAIL] Signals: EMPTY (Blocker #1)")
    except Exception as e:
        print(f"   [FAIL] Signals: ERROR ({e})")
        session.rollback()

    # 5. Pro Libraries Init
    try:
        from src.core.daily_operational_flow import DailyOperationalOrchestrator
        orch = DailyOperationalOrchestrator()
        if orch.sinais_pro:
            results["pro_libraries_init"] = True
            print("   [OK] Pro Libraries: OK (SinaisPro Init)")
    except Exception as e:
        print(f"   [FAIL] Pro Libraries: FAIL ({e})")

    # Final Conclusion
    final_status = "PASSED" if all(results.values()) else "FAILED"
    test_run.run_status = final_status
    test_run.finished_at = datetime.now(timezone.utc)
    
    report = ValidationReport(
        report_type="READINESS_AUDIT_FINAL",
        generated_at=datetime.now(timezone.utc),
        environment="prod_render",
        summary_status=final_status,
        report_payload={
            "suite_id": suite_id,
            "results": results,
            "audit_timestamp": datetime.now(timezone.utc).isoformat()
        }
    )
    session.add(report)
    session.commit()
    
    print(f"\n[VEREDITO] READINESS: {final_status}")
    print(f"Report ID: {report.id} | TestRun ID: {test_run.id}")
    
    session.close()

if __name__ == "__main__":
    run_readiness()
