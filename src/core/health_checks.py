import os
import json
from datetime import datetime, timedelta
from src.utils.time_utils import get_now_brt
from sqlalchemy import text

# B15 & B18: Health Checks and Freshness Guard
# Institutional Watchdog for IGTR (Cloud Ready)

class HealthCheckGuard:
    """
    ISA v5.0: Institutional Health and Freshness Gatekeeper.
    Fulfills Blocks 15 (Monitoring) and 18 (Freshness).
    Uses SovereignDatabaseManager for Cloud compatibility (SQLite or Postgres).
    """

    def _get_engine(self):
        from src.core.database_manager import SovereignDatabaseManager
        return SovereignDatabaseManager().engine

    def check_db_integrity(self) -> dict:
        try:
            engine = self._get_engine()
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return {"status": "HEALTHY", "message": "Connection established"}
        except Exception as e:
            return {"status": "CRITICAL", "message": str(e)}

    def check_market_data_freshness(self) -> dict:
        """
        Block 18: Guarantee data up to D-1 business day.
        Checks for market data in HDF5 file or in the sovereign DB.
        """
        # Strategy 1: Check HDF5 file timestamp
        hdf5_path = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"
        if os.path.exists(hdf5_path):
            try:
                import h5py
                with h5py.File(hdf5_path, 'r') as f:
                    last_sync_str = f.attrs.get('last_sync', '')
                    if last_sync_str:
                        last_sync = datetime.fromisoformat(last_sync_str)
                        if last_sync.tzinfo is None:
                            import pytz
                            last_sync = pytz.utc.localize(last_sync).astimezone(pytz.timezone("America/Sao_Paulo"))
                        
                        now = get_now_brt()
                        hours_ago = (now - last_sync).total_seconds() / 3600
                        
                        # D-1 Business Day adjustment
                        if now.weekday() == 0:  # Monday
                            d_minus_1 = now - timedelta(days=3)
                        elif now.weekday() == 6:  # Sunday
                            d_minus_1 = now - timedelta(days=2)
                        else:
                            d_minus_1 = now - timedelta(days=1)
                        d_minus_1_cutoff = d_minus_1.replace(hour=0, minute=0, second=0, microsecond=0)
                        
                        status = "HEALTHY" if last_sync >= d_minus_1_cutoff else "STALE"
                        return {
                            "status": status,
                            "max_timestamp": int(last_sync.timestamp()),
                            "max_datetime": last_sync.isoformat(),
                            "cutoff_required": d_minus_1_cutoff.isoformat(),
                            "is_fresh": status == "HEALTHY"
                        }
            except Exception:
                pass  # Fall through to Strategy 2

        # Strategy 2: Check sovereign DB for any recent data
        try:
            from sqlalchemy import inspect
            engine = self._get_engine()
            inspector = inspect(engine)
            
            if "candles_1h" in inspector.get_table_names():
                with engine.connect() as conn:
                    ts_result = conn.execute(text("SELECT MAX(timestamp) FROM candles_1h"))
                    max_ts = ts_result.scalar()
                    if max_ts:
                        max_dt = datetime.fromtimestamp(max_ts, tz=pytz.timezone("America/Sao_Paulo"))
                        now = get_now_brt()
                        if now.weekday() == 0:
                            d_minus_1 = now - timedelta(days=3)
                        elif now.weekday() == 6:
                            d_minus_1 = now - timedelta(days=2)
                        else:
                            d_minus_1 = now - timedelta(days=1)
                        d_minus_1_cutoff = d_minus_1.replace(hour=0, minute=0, second=0, microsecond=0)
                        status = "HEALTHY" if max_dt >= d_minus_1_cutoff else "STALE"
                        return {
                            "status": status,
                            "max_timestamp": max_ts,
                            "max_datetime": max_dt.isoformat(),
                            "cutoff_required": d_minus_1_cutoff.isoformat(),
                            "is_fresh": status == "HEALTHY"
                        }
        except Exception:
            pass

        # No market data source found at all
        return {
            "status": "STALE",
            "max_timestamp": 0,
            "max_datetime": "N/A",
            "cutoff_required": get_now_brt().isoformat(),
            "is_fresh": False,
            "message": "No market data source found (HDF5 or DB)"
        }

    def run_full_audit(self):
        report = {
            "timestamp": get_now_brt().isoformat(),
            "sovereign_db": self.check_db_integrity(),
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

