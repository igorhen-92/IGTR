import os
import sqlite3
import json
from datetime import datetime, timedelta

# B15 & B18: Health Checks and Freshness Guard
# Institutional Watchdog for IGTR

SOVEREIGN_DB = "igtr_sovereign.db"
MARKET_DATA_DB = "governance/market_data_institutional_v1.db"

class HealthCheckGuard:
    """
    ISA v5.0: Institutional Health and Freshness Gatekeeper.
    Fulfills Blocks 15 (Monitoring) and 18 (Freshness).
    """

    def check_db_integrity(self, db_path: str) -> dict:
        if not os.path.exists(db_path):
            return {"status": "CRITICAL", "message": f"DB not found: {db_path}"}
        
        try:
            conn = sqlite3.connect(db_path)
            conn.execute("SELECT 1")
            conn.close()
            return {"status": "HEALTHY", "message": "Connection established"}
        except Exception as e:
            return {"status": "CRITICAL", "message": str(e)}

    def check_market_data_freshness(self) -> dict:
        """
        Block 18: Guarantee data up to D-1 business day.
        """
        result = self.check_db_integrity(MARKET_DATA_DB)
        if result["status"] != "HEALTHY":
            return result

        conn = sqlite3.connect(MARKET_DATA_DB)
        cursor = conn.cursor()
        
        # Get Max Timestamp
        cursor.execute("SELECT MAX(timestamp) FROM candles_1h")
        max_ts = cursor.fetchone()[0]
        conn.close()

        if not max_ts:
            return {"status": "CRITICAL", "message": "No data in market_data_institutional_v1.db"}

        # Logic for D-1 business day
        # Today is current time from system. We need D-1 business day.
        now = datetime.now()
        
        # D-1 Business Day adjustment
        if now.weekday() == 0: # Monday
            d_minus_1 = now - timedelta(days=3) # Friday
        elif now.weekday() == 6: # Sunday
            d_minus_1 = now - timedelta(days=2) # Friday
        else:
            d_minus_1 = now - timedelta(days=1)
            
        d_minus_1_cutoff = d_minus_1.replace(hour=0, minute=0, second=0, microsecond=0)
        max_dt = datetime.fromtimestamp(max_ts)

        status = "HEALTHY" if max_dt >= d_minus_1_cutoff else "STALE"
        
        return {
            "status": status,
            "max_timestamp": max_ts,
            "max_datetime": max_dt.isoformat(),
            "cutoff_required": d_minus_1_cutoff.isoformat(),
            "is_fresh": status == "HEALTHY"
        }

    def run_full_audit(self):
        report = {
            "timestamp": datetime.now().isoformat(),
            "sovereign_db": self.check_db_integrity(SOVEREIGN_DB),
            "market_data": self.check_market_data_freshness(),
            "resources": {"status": "SKIPPED", "message": "Standard lib only mode"}
        }
        
        # Block 18 Enforcement: Locking the day if stale
        if not report["market_data"].get("is_fresh", False):
            report["operational_status"] = "NO-GO (STALE DATA)"
        else:
            report["operational_status"] = "GO"
            
        return report

if __name__ == "__main__":
    guard = HealthCheckGuard()
    full_report = guard.run_full_audit()
    print(json.dumps(full_report, indent=4))
