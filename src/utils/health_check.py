import h5py
import pandas as pd
import datetime
import os
import sys

H5_PATH = 'src/dashboard/data/hml/market_ticks_base_2Y.hdf5'

def check_system_health():
    print("🏥 [IGTR-HEALTH] Starting Observability Check...")
    errors = 0

    # 1. Physical Presence
    if not os.path.exists(H5_PATH):
        print("❌ CRITICAL: HDF5 file missing at src/dashboard/data/hml/")
        errors += 1
    else:
        print("✅ HDF5: Physical presence verified.")

    # 2. Freshness Check (D-1 Rule)
    try:
        f = h5py.File(H5_PATH, 'r')
        last_sync = f.attrs.get('last_sync', 'unknown')
        print(f"📡 LAST SYNC (Metadata): {last_sync}")

        # Check a major ticker (PETR4) for D-1
        if 'PETR4' in f:
            dset = f['PETR4'][:]
            max_ts = pd.to_datetime(dset[-1]['timestamp'], unit='s')
            today = datetime.datetime.now().date()
            # 2026-03-30 was Monday. 2026-04-01 is Wednesday.
            # D-1 should be 2026-03-31 or 2026-03-30 depending on last trade.
            if max_ts.date() >= (today - datetime.timedelta(days=2)):
                print(f"✅ FRESHNESS: PETR4 D-1 verified ({max_ts.date()})")
            else:
                print(f"⚠️ WARNING: Data might be stale ({max_ts.date()})")
        else:
            print("❌ ERROR: Ticker PETR4 missing from HDF5.")
            errors += 1
        f.close()
    except Exception as e:
        print(f"❌ ERROR: Failed to read HDF5: {e}")
        errors += 1

    # 3. Overall Readiness
    if errors == 0:
        print("\n🏆 SYSTEM STATUS: **OPERACIONAL, AUDITÁVEL E ESTÁVEL**")
        return True
    else:
        print(f"\n⚠️ SYSTEM STATUS: **INCONSISTENTE** ({errors} errors)")
        return False

if __name__ == "__main__":
    success = check_system_health()
    if not success:
        sys.exit(1)
