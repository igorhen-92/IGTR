import os
import json
import h5py
import requests
from datetime import datetime
from src.core.contracts import SovereignSetupList
from src.core.tick_ingestion_manager import TickIngestionManager

def run_readiness_checks():
    print("="*60)
    print("      [ IGTR PRODUCTION READINESS GATE - V8.3 ]")
    print("="*60)
    
    checks = []
    
    # Check 1: Data Sovereignty (HDF5)
    print("1. Auditing Data Sovereignty...")
    tick_stats = TickIngestionManager.get_tick_distribution("CEAB3", "5m")
    if tick_stats.get("status") == "STREAMS_HEALTHY":
        print(f"   ✅ HDF5 Healthy: {tick_stats['last_sync']} (Age: {tick_stats['age_hours']}h)")
        checks.append(True)
    else:
        print(f"   ❌ HDF5 Stale or Missing: {tick_stats.get('status')}")
        checks.append(False)
        
    # Check 2: Elite Edge Density
    print("\n2. Auditing Elite Edge Density...")
    prod_path = "src/dashboard/data/setups_prod.json"
    try:
        with open(prod_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            elite_count = sum(1 for s in data if s.get("sharpe_ratio", 0) >= 1.5)
            if elite_count >= 10:
                print(f"   ✅ Edge Validated: {elite_count} Elite Setups found (Sharpe >= 1.5).")
                checks.append(True)
            else:
                print(f"   ⚠️ Edge Insufficient: Only {elite_count} Elite Setups found.")
                checks.append(False)
    except Exception as e:
        print(f"   ❌ Data Access Fail: {e}")
        checks.append(False)

    # Check 3: Schema Integrity
    print("\n3. Auditing Schema Integrity...")
    try:
        with open(prod_path, "r", encoding="utf-8") as f:
            SovereignSetupList(setups=json.load(f))
        print("   ✅ Schema Validated: Pydantic Sovereign Contract compliant.")
        checks.append(True)
    except Exception as e:
        print(f"   ❌ Schema Violation: {e}")
        checks.append(False)

    # Check 4: Backend Health (E2E)
    print("\n4. Auditing Backend E2E Health...")
    try:
        res = requests.get("http://127.0.0.1:8000/api/health", timeout=5)
        health = res.json()
        if health.get("status") == "DATA_PIPELINE_OK":
            print("   ✅ API Healthy: DATA_PIPELINE_OK")
            checks.append(True)
        else:
            print(f"   ❌ API Not Healthy: {health.get('status')}")
            checks.append(False)
    except Exception:
        print("   ❌ API Offline: Dashboard port 8000 inaccessible.")
        checks.append(False)

    # Final Verdict
    print("\n" + "="*60)
    if all(checks):
        print("      🚀 [ VERDITO: READY FOR PRODUCTION (V8.3) ]")
    else:
        print("      🛑 [ VERDITO: PRODUCTION REJECTED - GAPS DETECTED ]")
    print("="*60)
    
    return all(checks)

if __name__ == "__main__":
    run_readiness_checks()
