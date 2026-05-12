import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.wave3_execution import ExecutionGovernanceLayer
from src.core.wave3_risk import InstitutionalRiskEngine
from src.models.wave3 import ExecutionSignal, ExecutionOrder, ExecutionFill, RiskCheckLog

def run_w3_paper_pilot():
    print("--- IGTR WAVE 3: PAPER TRADING PILOT (Execution Governance) ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        
        now = datetime.now(timezone.utc)
        
        simulations = [
            {
                "id": "Signal 1 (Healthy BUY)",
                "ticker": "PETR4",
                "direction": "BUY",
                "signal_type": "ENTRY",
                "signal_ts": now,
                "price": 38.50,
                "qty": 200,
                "trade_risk": 0.015,
                "daily_loss": 0.02,
                "cluster_exp": 0.10,
            },
            {
                "id": "Signal 2 (Stale Signal - 10 min old)",
                "ticker": "VALE3",
                "direction": "BUY",
                "signal_type": "ENTRY",
                "signal_ts": now - timedelta(minutes=10),
                "price": 62.10,
                "qty": 100,
                "trade_risk": 0.01,
                "daily_loss": 0.01,
                "cluster_exp": 0.05,
            },
            {
                "id": "Signal 3 (Excessive Daily Loss)",
                "ticker": "BBDC4",
                "direction": "SELL",
                "signal_type": "REVERSAL",
                "signal_ts": now,
                "price": 14.80,
                "qty": 500,
                "trade_risk": 0.01,
                "daily_loss": 0.08,  # 8% - above 5% limit
                "cluster_exp": 0.10,
            },
            {
                "id": "Signal 4 (Kill Switch Test)",
                "ticker": "MGLU3",
                "direction": "BUY",
                "signal_type": "ENTRY",
                "signal_ts": now,
                "price": 2.30,
                "qty": 1000,
                "trade_risk": 0.01,
                "daily_loss": 0.01,
                "cluster_exp": 0.05,
            },
            {
                "id": "Signal 5 (Duplicate of Signal 1)",
                "ticker": "PETR4",
                "direction": "BUY",
                "signal_type": "ENTRY",
                "signal_ts": now,  # Same hash as Signal 1
                "price": 38.50,
                "qty": 200,
                "trade_risk": 0.015,
                "daily_loss": 0.02,
                "cluster_exp": 0.10,
            },
        ]
        
        for i, sim in enumerate(simulations):
            # Activate Kill Switch before Signal 4
            if i == 3:
                print("\n[!!!] ATIVANDO KILL SWITCH...")
                InstitutionalRiskEngine.activate_kill_switch()
            
            print(f"\n{'='*60}")
            print(f"Processing {sim['id']}:")
            
            result = ExecutionGovernanceLayer.process_signal(
                session=session,
                source="PAPER",
                ticker=sim["ticker"],
                direction=sim["direction"],
                signal_type=sim["signal_type"],
                signal_timestamp=sim["signal_ts"],
                intended_price=sim["price"],
                quantity=sim["qty"],
                trade_risk_pct=sim["trade_risk"],
                daily_loss_pct=sim["daily_loss"],
                cluster_exposure_pct=sim["cluster_exp"],
                broker_adapter="PAPER"
            )
            
            print(f"Final Status: {result['final_status']}")
            print(f"Risk Verdict: {result['risk_verdict']}")
            if result['fill_id']:
                fill = session.query(ExecutionFill).get(result['fill_id'])
                if fill:
                    print(f"Fill Price: {fill.fill_price} | Slippage: {fill.slippage_bps} bps | Latency: {fill.latency_ms} ms")
        
        # Deactivate Kill Switch for cleanup
        InstitutionalRiskEngine.deactivate_kill_switch()
        
        session.commit()
        
        # === FORENSICS REPORT ===
        print(f"\n{'='*60}")
        print("[FORENSICS REPORT]")
        signals = session.query(ExecutionSignal).filter_by(source="PAPER").all()
        print(f"Total Signals Received: {len(signals)}")
        
        orders = session.query(ExecutionOrder).filter_by(broker_adapter="PAPER").all()
        print(f"Total Orders Created: {len(orders)}")
        
        fills = session.query(ExecutionFill).all()
        paper_fills = [f for f in fills if f.broker_fill_id and f.broker_fill_id.startswith("PAPER")]
        print(f"Total Fills: {len(paper_fills)}")
        
        risk_logs = session.query(RiskCheckLog).all()
        approved = len([r for r in risk_logs if r.verdict == "APPROVED"])
        rejected = len([r for r in risk_logs if r.verdict != "APPROVED"])
        print(f"Risk Approved: {approved} | Risk Rejected: {rejected}")
        
        # Cleanup (respeitando FK order: fills -> orders -> risk_logs -> signals)
        for f in paper_fills:
            session.delete(f)
        session.flush()
        for o in orders:
            session.delete(o)
        session.flush()
        for r in risk_logs:
            session.delete(r)
        session.flush()
        for s in signals:
            if s.source == "PAPER":
                session.delete(s)
        session.commit()
        print("\n[CLEANUP] Registros de teste removidos.")

if __name__ == "__main__":
    run_w3_paper_pilot()
