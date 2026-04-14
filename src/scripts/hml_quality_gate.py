import h5py
import numpy as np
from datetime import datetime
from src.services.data_quality.reconciliation_service import DataQualityReconciler
from src.models.market_data import MarketBar
from src.utils.logger import base_logger as logger

def run_quality_gate(h5_path: str = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"):
    print(f"🕵️ [IGTR-QUALITY-GATE] Checking HML Baseline: {h5_path}")
    
    with h5py.File(h5_path, 'r') as f:
        total_assets = len(f.keys())
        failed_assets = 0
        total_bars_checked = 0
        integrity_violations = 0
        
        for asset in f.keys():
            data = f[asset][:]
            asset_success = True
            
            # Use structured data from data sync
            # dt = [('timestamp', 'i8'), ('price', 'f4'), ('volume', 'f4')]
            for row in data:
                total_bars_checked += 1
                
                # Logic: In HML HDF5 we store price as Close (simple)
                # To recreate OHLC for Rule 10 we'd need more data, 
                # but we validate structural Price/Volume/Time sanity.
                
                # Consolidated institutional schema check
                # dt = [('timestamp', 'i8'), ('open', 'f4'), ('high', 'f4'), ('low', 'f4'), ('close', 'f4'), ('volume', 'f4'), ('bid', 'f4'), ('ask', 'f4')]
                
                bar = MarketBar(
                    instrument_id=asset,
                    time=datetime.fromtimestamp(row[0]),
                    open=row[1],
                    high=row[2],
                    low=row[3],
                    close=row[4],
                    volume=row[5]
                )
                
                # Rule 10: Structural Validation
                if not DataQualityReconciler.validate_bar_integrity(bar):
                    integrity_violations += 1
                    asset_success = False
                
                # Rule 6: Bid/Ask Snapshot Sanity
                if row[6] >= row[7]: # Bid >= Ask (Rule 10 violation)
                    logger.error(f"[Quality] Integrity Violation: Bid {row[6]} >= Ask {row[7]} for {asset}")
                    integrity_violations += 1
                    asset_success = False
            
            if not asset_success:
                failed_assets += 1
                print(f"❌ Asset {asset} failed quality gate.")
            # else:
            #     print(f"✅ Asset {asset} passed.")

        print("\n--- [QUALITY REPORT] ---")
        print(f"Total Assets: {total_assets}")
        print(f"Total Bars:   {total_bars_checked}")
        print(f"Violations:   {integrity_violations}")
        print(f"Success Rate: {((total_assets - failed_assets) / total_assets) * 100:.2f}%")
        
        if failed_assets == 0:
            print("🚀 STATUS: READY FOR PRODUCTION (HML)")
        else:
            print("🛑 STATUS: BLOCKED. Integrity violations found.")

if __name__ == "__main__":
    run_quality_gate()
