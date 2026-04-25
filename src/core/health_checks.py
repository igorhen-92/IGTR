import os
import sys
import json
import psutil
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables for DB connectivity
load_dotenv('.env')
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', 'infra', 'Config', '.env'))

from src.utils.time_utils import get_now_brt
from sqlalchemy import text

def enforce_memory_limit(mb_limit=500):
    """
    Auto-Healing Real (Item 3 da Sprint):
    Lido a cada ciclo por workers pesados.
    Se o consumo individual passar do limite (OOM preventivo), suicida.
    """
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()
    mem_mb = mem_info.rss / (1024 * 1024)
    
    if mem_mb > mb_limit:
        print(f"[FATAL OOM PREVENTION] Processo {os.getpid()} atingiu {mem_mb:.2f}MB (Lim: {mb_limit}MB).")
        try:
            from src.core.database_manager import SovereignDatabaseManager
            engine = SovereignDatabaseManager().engine
            with engine.connect() as conn:
                conn.execute(text(
                    "INSERT INTO ops.system_health (health_status, memory_mb, note) VALUES ('OOM_KILLED', :m, 'Auto-Suicídio Preventivo (500MB Limit)')"
                ), {"m": mem_mb})
                conn.commit()
        except Exception as e:
            print("Falha ao injetar log de suicide OOM:", e)
        print(f"[KILL] Terminando Worker {os.getpid()} graciosamente via SIGTERM para re-spawn.")
        os.kill(os.getpid(), 15) # SIGTERM (Graceful kill allowed by PM2)
        sys.exit(1)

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
        Prioritizes the sovereign DB (Postgres) over local HDF5.
        """
        now = get_now_brt()
        
        # Institutional D-1 Business Day adjustment
        if now.weekday() == 0:  # Monday looks for Friday
            d_minus_1 = now - timedelta(days=3)
        elif now.weekday() == 6:  # Sunday looks for Friday
            d_minus_1 = now - timedelta(days=2)
        else:
            d_minus_1 = now - timedelta(days=1)
        d_minus_1_cutoff = d_minus_1.replace(hour=0, minute=0, second=0, microsecond=0)

        # Strategy 1: Check sovereign DB (Official Source of Truth)
        try:
            from sqlalchemy import inspect
            import pytz
            engine = self._get_engine()
            inspector = inspect(engine)
            
            if "market_bars" in inspector.get_table_names():
                with engine.connect() as conn:
                    ts_result = conn.execute(text("SELECT MAX(time) FROM market_bars"))
                    max_dt = ts_result.scalar()
                    
                    if max_dt:
                        if max_dt.tzinfo is None:
                            max_dt = pytz.utc.localize(max_dt).astimezone(pytz.timezone("America/Sao_Paulo"))
                        else:
                            max_dt = max_dt.astimezone(pytz.timezone("America/Sao_Paulo"))
                            
                        status = "HEALTHY" if max_dt >= d_minus_1_cutoff else "STALE"
                        return {
                            "status": status,
                            "max_timestamp": int(max_dt.timestamp()),
                            "max_datetime": max_dt.isoformat(),
                            "cutoff_required": d_minus_1_cutoff.isoformat(),
                            "is_fresh": status == "HEALTHY",
                            "source": "database"
                        }
        except Exception:
            pass

        # Strategy 2: Check HDF5 file (Legacy/Fallback)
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
                        
                        status = "HEALTHY" if last_sync >= d_minus_1_cutoff else "STALE"
                        return {
                            "status": status,
                            "max_timestamp": int(last_sync.timestamp()),
                            "max_datetime": last_sync.isoformat(),
                            "cutoff_required": d_minus_1_cutoff.isoformat(),
                            "is_fresh": status == "HEALTHY",
                            "source": "hdf5"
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

