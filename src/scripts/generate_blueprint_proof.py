import os
import sys
import pandas as pd
from datetime import datetime

# Add project root to path
sys.path.append(os.getcwd())

from src.core.universal_orchestrator import UniversalBlueprintOrchestrator
from src.core.database_manager import SovereignDatabaseManager

def generate_hard_proof():
    print("="*60)
    print("      IGTR - UNIVERSAL BLUEPRINT HARD PROOF GENERATOR")
    print("="*60)
    
    # 1. Setup
    orch = UniversalBlueprintOrchestrator()
    db = SovereignDatabaseManager()
    
    # Sample Data (Using Real Market Data if available, fallback to mock)
    asset = "B3SA3"
    print(f"[*] Targeting Asset: {asset}")
    
    try:
        # Load real data from DB
        df = db.get_market_bars(asset, limit=300)
        if df.empty or len(df) < 50:
            print("[!] Insufficient real data found for B3SA3, using mock data for proof.")
            # Mock data for proof
            dates = pd.date_range(end=datetime.now(), periods=300, freq='h')
            base_prices = [10.0 + i*0.01 for i in range(300)]
            df = pd.DataFrame({
                'timestamp': dates.astype(int) // 10**9,
                'open': base_prices,
                'high': [p + 0.1 for p in base_prices],
                'low': [p - 0.1 for p in base_prices],
                'close': [p + 0.05 for p in base_prices],
                'volume': [1000 for _ in range(300)],
                'instrument_id': [asset for _ in range(300)]
            })
            
            # Force DONCH (Donchian Breakout)
            df.iloc[-1, df.columns.get_loc('close')] = 50.0 
            df.iloc[-1, df.columns.get_loc('high')] = 50.1
            df.iloc[-1, df.columns.get_loc('open')] = 49.0
        
        # 2. Execution Cycle
        portfolio = {"total_exposure": 5000.0, "drawdown": 0.02}
        limits = {"max_exposure": 20000.0, "max_drawdown": 0.1}
        
        result = orch.run_full_blueprint_cycle(
            asset=asset,
            setup_id="IBREAK_V5_PRO",
            market_data_df=df,
            portfolio_snapshot=portfolio,
            risk_limits=limits
        )
        
        # 3. Validation
        if result["status"] == "SUCCESS":
            print("\n" + "="*40)
            print("        AUDIT EVIDENCE PACK (11 STEPS)")
            print("="*40)
            evidence = result["evidence"]
            
            for i in range(1, 12):
                step_key = f"step_{i}"
                if step_key in evidence:
                    data = evidence[step_key]
                    status = "OK PASS" if "metadata" in data else "PARTIAL"
                    print(f"Step {i:02d}: {status}")
            
            print("\n[*] PERSISTENCE PROOF (PG):")
            from src.core.database_manager import BlueprintAuditTrail
            with db.get_session() as session:
                audit = session.query(BlueprintAuditTrail).filter_by(decision_id=result["audit_id"]).first()
                if audit:
                    print(f"  [OK] Record found in PG: {audit.decision_id}")
                    print(f"  [OK] Step 11 Integrity: {audit.integrity_status}")
                else:
                    print("  [FAIL] Record not found in PG.")
                    
        else:
            print(f"[X] Cycle Failed: {result.get('error')}")

    except Exception as e:
        print(f"[ERROR] Critical Error during Proof Generation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    generate_hard_proof()
