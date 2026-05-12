import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.wave4_operations import TradingSessionEngine
from src.core.wave4_capital import CapitalGovernanceEngine
from src.core.wave4_reconciliation import ReconciliationEngine
from src.core.wave3_execution import ExecutionGovernanceLayer
from src.core.wave3_risk import InstitutionalRiskEngine
from src.models.wave3 import ExecutionSignal, ExecutionOrder, ExecutionFill, RiskCheckLog
from src.models.wave4 import ReconciliationLog, OperationalIncident

def run_w4_shadow_pilot():
    print("--- IGTR WAVE 4: SHADOW TRADING PILOT (Live Operations) ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        
        now = datetime.now(timezone.utc)
        
        # === STEP 1: Market Phase Check ===
        print("\n[1] MARKET PHASE CHECK:")
        phase = TradingSessionEngine.get_market_phase()
        print(f"Phase: {phase['phase']} | Can Enter: {phase['can_enter']} | Can Exit: {phase['can_exit']}")
        print(f"Reason: {phase['reason']}")
        
        # === STEP 2: Capital Governance ===
        print("\n[2] CAPITAL GOVERNANCE:")
        total_capital = 100000.0
        
        allocations = [
            {"name": "TREND_FOLLOWING", "allocated": 30000, "exposure": 10000},
            {"name": "MEAN_REVERSION", "allocated": 30000, "exposure": 25000},
            {"name": "RESERVA", "allocated": 40000, "exposure": 0},
        ]
        
        total_exposure = sum(a["exposure"] for a in allocations)
        portfolio_heat = CapitalGovernanceEngine.calculate_heat(total_exposure, total_capital)
        print(f"Portfolio Heat: {portfolio_heat:.2%} (Threshold: 60%)")
        
        for alloc in allocations:
            print(f"  Bucket [{alloc['name']}]: {alloc['exposure']:,.0f} / {alloc['allocated']:,.0f}")
        
        # Tenta alocar 6000 no Trend Following
        trade_check = CapitalGovernanceEngine.check_allocation(
            trade_value=6000,
            bucket_exposure=allocations[0]["exposure"],
            bucket_limit=allocations[0]["allocated"],
            total_capital=total_capital,
            total_exposure=total_exposure
        )
        print(f"\nNew Trade (6k TREND): {trade_check['verdict']} | Heat: {trade_check['new_heat']:.2%}")
        
        # Tenta alocar 30000 (overexposure)
        trade_check_big = CapitalGovernanceEngine.check_allocation(
            trade_value=30000,
            bucket_exposure=allocations[1]["exposure"],
            bucket_limit=allocations[1]["allocated"],
            total_capital=total_capital,
            total_exposure=total_exposure
        )
        print(f"Big Trade (30k MEAN_REV): {trade_check_big['verdict']} | Breaker: {trade_check_big['breaker']}")
        
        # === STEP 3: Shadow Execution (Paper) ===
        print("\n[3] SHADOW EXECUTION (Paper Trading):")
        
        shadow_signals = [
            {"ticker": "PETR4", "direction": "BUY", "price": 38.50, "qty": 200},
            {"ticker": "VALE3", "direction": "SELL", "price": 62.10, "qty": 100},
        ]
        
        fill_results = []
        for sig in shadow_signals:
            result = ExecutionGovernanceLayer.process_signal(
                session=session,
                source="SHADOW",
                ticker=sig["ticker"],
                direction=sig["direction"],
                signal_type="ENTRY",
                signal_timestamp=now,
                intended_price=sig["price"],
                quantity=sig["qty"],
                broker_adapter="PAPER"
            )
            print(f"  {sig['ticker']} {sig['direction']}: {result['final_status']}")
            fill_results.append({"signal": sig, "result": result})
        
        session.commit()
        
        # === STEP 4: Reconciliation ===
        print("\n[4] RECONCILIATION:")
        
        for fr in fill_results:
            if fr["result"]["fill_id"]:
                fill = session.get(ExecutionFill, fr["result"]["fill_id"])
                if fill:
                    recon = ReconciliationEngine.reconcile_signal_vs_fill(
                        signal_price=fr["signal"]["price"],
                        fill_price=fill.fill_price,
                        signal_qty=fr["signal"]["qty"],
                        fill_qty=fill.fill_quantity
                    )
                    print(f"  {fr['signal']['ticker']}: {recon['status']} (Drift: {recon['drift_pct']}%)")
                    
                    # Persist reconciliation
                    recon_log = ReconciliationLog(
                        recon_type="SIGNAL_VS_FILL",
                        signal_id=fr["result"]["signal_id"],
                        order_id=fr["result"]["order_id"],
                        status=recon["status"],
                        drift_pct=recon["drift_pct"],
                        details={"description": recon["details"]}
                    )
                    session.add(recon_log)
        
        # === STEP 5: Anomaly Detection ===
        print("\n[5] ANOMALY DETECTION:")
        anomalies = ReconciliationEngine.detect_anomalies(
            signals_count=2,
            fills_count=2,
            avg_latency_ms=55.0,
            avg_slippage_bps=5.0
        )
        print(f"  Has Anomalies: {anomalies['has_anomalies']} | Severity: {anomalies['severity']}")
        
        # Simula anomalia de slippage alto
        anomalies_bad = ReconciliationEngine.detect_anomalies(
            signals_count=10,
            fills_count=10,
            avg_latency_ms=800.0,
            avg_slippage_bps=55.0
        )
        print(f"  [SIMULATED] High Slippage Scenario: Severity={anomalies_bad['severity']} | Action={anomalies_bad['action']}")
        for a in anomalies_bad["anomalies"]:
            print(f"    -> {a}")
        
        if anomalies_bad["severity"] == "CRITICAL":
            incident = OperationalIncident(
                severity="CRITICAL",
                category="EXECUTION",
                description="Shadow pilot detected critical slippage anomaly",
                details={"anomalies": anomalies_bad["anomalies"]}
            )
            session.add(incident)
        
        # === STEP 6: Overnight Exposure Check ===
        print("\n[6] OVERNIGHT EXPOSURE CHECK:")
        overnight = TradingSessionEngine.check_overnight_exposure(open_positions=2)
        print(f"  Has Overnight: {overnight['has_overnight']} | Severity: {overnight['severity']}")
        
        session.commit()
        
        # === FORENSICS REPORT ===
        print(f"\n{'='*60}")
        print("[FORENSICS REPORT]")
        
        shadow_signals_db = session.query(ExecutionSignal).filter_by(source="SHADOW").all()
        print(f"Shadow Signals: {len(shadow_signals_db)}")
        
        recon_logs = session.query(ReconciliationLog).all()
        print(f"Reconciliation Logs: {len(recon_logs)}")
        
        incidents = session.query(OperationalIncident).all()
        print(f"Incidents: {len(incidents)}")
        for inc in incidents:
            print(f"  [{inc.severity}] {inc.description}")
        
        # Cleanup
        for r in recon_logs:
            session.delete(r)
        for inc in incidents:
            session.delete(inc)
        session.flush()
        
        shadow_fills = []
        shadow_orders = []
        shadow_risk_logs = []
        for sig in shadow_signals_db:
            orders = session.query(ExecutionOrder).filter_by(signal_id=sig.signal_id).all()
            for o in orders:
                fills = session.query(ExecutionFill).filter_by(order_id=o.order_id).all()
                shadow_fills.extend(fills)
            shadow_orders.extend(orders)
            risk_logs = session.query(RiskCheckLog).filter_by(signal_id=sig.signal_id).all()
            shadow_risk_logs.extend(risk_logs)
        
        for f in shadow_fills:
            session.delete(f)
        session.flush()
        for o in shadow_orders:
            session.delete(o)
        session.flush()
        for r in shadow_risk_logs:
            session.delete(r)
        session.flush()
        for sig in shadow_signals_db:
            session.delete(sig)
        session.commit()
        print("\n[CLEANUP] Registros shadow removidos.")

if __name__ == "__main__":
    run_w4_shadow_pilot()
