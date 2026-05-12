"""
IGTR P0 Chaos Test — validates all P0 fixes under adversarial conditions.
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from dotenv import load_dotenv
load_dotenv()

def run_chaos_tests():
    from src.core.database_manager import SovereignDatabaseManager
    from src.core.wave3_risk import InstitutionalRiskEngine
    from src.core.wave3_execution import ExecutionGovernanceLayer
    from src.core.wave2_research import ResearchIntelligenceEngine
    from src.core.wave2_temporal import WalkForwardEngine
    from src.core.wave2_quant import QuantRobustnessEngine
    from datetime import datetime, timezone, timedelta
    import random
    
    db = SovereignDatabaseManager()
    passed = 0
    failed = 0
    
    def check(name, condition):
        nonlocal passed, failed
        if condition:
            print(f"  [PASS] {name}")
            passed += 1
        else:
            print(f"  [FAIL] {name}")
            failed += 1
    
    # ==============================
    # P0-1: KILL SWITCH PERSISTENTE
    # ==============================
    print("\n=== P0-1: KILL SWITCH PERSISTENTE ===")
    
    with db.get_session() as session:
        # Clean up any existing test freezes
        from sqlalchemy import text
        session.execute(text("DELETE FROM igtr.operational_freezes WHERE owner_id = 'CHAOS_TEST'"))
        session.commit()
    
    with db.get_session() as session:
        # Activate freeze
        freeze_id = InstitutionalRiskEngine.activate_kill_switch(
            session, reason="CHAOS_TEST: Kill Switch persistence", 
            owner="CHAOS_TEST", scope="GLOBAL"
        )
        session.commit()
        check("Freeze activated in DB", freeze_id is not None)
    
    # Simulate restart (new session)
    with db.get_session() as session:
        is_frozen = InstitutionalRiskEngine.is_frozen(session, "GLOBAL")
        check("Freeze survives restart (new session)", is_frozen)
    
    # Risk check should reject during freeze
    with db.get_session() as session:
        result = InstitutionalRiskEngine.check_risk(
            signal_timestamp=datetime.now(timezone.utc),
            trade_risk_pct=0.01, daily_loss_pct=0.02,
            cluster_exposure_pct=0.10, session=session
        )
        check("Risk Engine rejects during freeze", result["verdict"] == "KILL_SWITCH")
    
    # Deactivate and verify
    with db.get_session() as session:
        count = InstitutionalRiskEngine.deactivate_kill_switch(session, "GLOBAL", "CHAOS_TEST")
        session.commit()
        check("Freeze deactivated", count > 0)
    
    with db.get_session() as session:
        is_frozen = InstitutionalRiskEngine.is_frozen(session, "GLOBAL")
        check("Freeze confirmed deactivated", not is_frozen)
    
    with db.get_session() as session:
        result = InstitutionalRiskEngine.check_risk(
            signal_timestamp=datetime.now(timezone.utc),
            trade_risk_pct=0.01, daily_loss_pct=0.02,
            cluster_exposure_pct=0.10, session=session
        )
        check("Risk Engine approves after deactivation", result["verdict"] == "APPROVED")

    # ==============================
    # P0-2: REAL OPERATIONAL FREEZE
    # ==============================
    print("\n=== P0-2: REAL OPERATIONAL FREEZE ===")
    
    with db.get_session() as session:
        freeze_id = InstitutionalRiskEngine.activate_kill_switch(
            session, reason="CHAOS_TEST: Execution block", owner="CHAOS_TEST"
        )
        session.commit()
    
    with db.get_session() as session:
        result = ExecutionGovernanceLayer.process_signal(
            session=session, source="CHAOS_TEST", ticker="VALE3",
            direction="BUY", signal_type="ENTRY",
            signal_timestamp=datetime.now(timezone.utc),
            intended_price=68.50, quantity=100,
            broker_adapter="PAPER"
        )
        check("Execution blocked during freeze", result["final_status"] == "FROZEN")
    
    with db.get_session() as session:
        InstitutionalRiskEngine.deactivate_kill_switch(session, "GLOBAL", "CHAOS_TEST")
        session.commit()
    
    with db.get_session() as session:
        session.execute(text("DELETE FROM igtr.operational_freezes WHERE owner_id = 'CHAOS_TEST'"))
        session.commit()

    # ==============================
    # P0-3: DEAD ZONE V2 (PROXIMITY)
    # ==============================
    print("\n=== P0-3: DEAD ZONE V2 (PROXIMITY) ===")
    
    dead_zones = [{
        "toxic_parameters": {"fast_sma": 10.0, "slow_sma": 50.0, "rsi_threshold": 80.0},
        "zone_signature": "RSI_OVERBOUGHT_SMA_CROSS",
        "primary_failure_reason": "OVERFIT_RSI_BOUNDARY",
        "dead_zone_radius": 0.15
    }]
    
    # Exact match (should block)
    r = ResearchIntelligenceEngine.evaluate_dead_zone_risk(
        {"fast_sma": 10.0, "slow_sma": 50.0, "rsi_threshold": 80.0}, dead_zones
    )
    check("Exact match blocked", r["is_dead_zone"])
    
    # Near match (1 unit change — should STILL block)
    r = ResearchIntelligenceEngine.evaluate_dead_zone_risk(
        {"fast_sma": 11.0, "slow_sma": 50.0, "rsi_threshold": 79.0}, dead_zones
    )
    check("Near match (1-unit escape) blocked", r["is_dead_zone"])
    
    # Far match (should pass)
    r = ResearchIntelligenceEngine.evaluate_dead_zone_risk(
        {"fast_sma": 25.0, "slow_sma": 100.0, "rsi_threshold": 50.0}, dead_zones
    )
    check("Far match allowed", not r["is_dead_zone"])
    
    # Empty dead zones (should pass)
    r = ResearchIntelligenceEngine.evaluate_dead_zone_risk({"fast_sma": 10.0}, [])
    check("No dead zones = allowed", not r["is_dead_zone"])

    # ==============================
    # P0-4: QUANT ROBUSTNESS
    # ==============================
    print("\n=== P0-4: QUANT ROBUSTNESS ===")
    
    # Generate realistic returns
    random.seed(42)
    returns = [0.001 + random.gauss(0, 0.02) for _ in range(200)]
    
    report = QuantRobustnessEngine.full_robustness_report(returns)
    check("Sortino calculated", report["sortino"] != 0)
    check("Calmar calculated", report["calmar"] != 0)
    check("CVaR calculated", report["cvar_95"] != 0)
    check("Ulcer Index calculated", report["ulcer_index"] != 0)
    check("Max DD calculated", report["max_drawdown"] > 0)
    check("Dist stability calculated", report["distribution_stability"] > 0)
    print(f"    Report: {report}")
    
    # Sharpe fix: identical returns should give 0 (not crash)
    sharpe = WalkForwardEngine.calculate_sharpe([0.01] * 50)
    check("Sharpe: constant returns = 0", sharpe == 0.0)
    
    # Sharpe fix: sample stdev vs population
    sharpe_small = WalkForwardEngine.calculate_sharpe([0.01, 0.02])
    check("Sharpe: small sample works", sharpe_small != 0)
    
    # Rolling WFA
    rolling = WalkForwardEngine.rolling_walk_forward(returns, n_windows=5)
    check("Rolling WFA: windows > 0", rolling["n_windows"] > 0)
    check("Rolling WFA: consistency calculated", rolling["consistency_score"] >= 0)
    print(f"    Rolling: {rolling['n_windows']} windows, consistency={rolling['consistency_score']}, class={rolling['rolling_classification']}")
    
    # ==============================
    # P0-5: SIGNAL SAFETY
    # ==============================
    print("\n=== P0-5: SIGNAL SAFETY ===")
    
    # Future signal rejection
    with db.get_session() as session:
        result = InstitutionalRiskEngine.check_risk(
            signal_timestamp=datetime.now(timezone.utc) + timedelta(hours=1),
            trade_risk_pct=0.01, daily_loss_pct=0.02,
            cluster_exposure_pct=0.10, session=session
        )
        check("Future signal rejected", result["verdict"] == "REJECTED")
    
    # Stale signal rejection
    with db.get_session() as session:
        result = InstitutionalRiskEngine.check_risk(
            signal_timestamp=datetime.now(timezone.utc) - timedelta(minutes=10),
            trade_risk_pct=0.01, daily_loss_pct=0.02,
            cluster_exposure_pct=0.10, session=session
        )
        check("Stale signal rejected", result["verdict"] == "REJECTED")
    
    # ==============================
    # SCHEMA INTEGRITY
    # ==============================
    print("\n=== SCHEMA INTEGRITY ===")
    with db.get_session() as session:
        r = session.execute(text("SELECT 1 FROM igtr.operational_freezes LIMIT 1"))
        check("operational_freezes table exists", True)
        
        v = session.execute(text("SELECT version_num FROM alembic_version")).scalar()
        check(f"Alembic head: {v}", v == "6dc8b36039f3")
    
    # ==============================
    # SUMMARY
    # ==============================
    total = passed + failed
    print(f"\n{'='*50}")
    print(f"CHAOS TEST RESULT: {passed}/{total} PASSED, {failed} FAILED")
    print(f"{'='*50}")
    return failed == 0

if __name__ == "__main__":
    success = run_chaos_tests()
    sys.exit(0 if success else 1)
