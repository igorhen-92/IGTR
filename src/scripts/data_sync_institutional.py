import os
import datetime
import h5py
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from src.models.market import Instrument, Universe
from src.models.ops import IngestRun, ProviderLog
from src.services.ingestion.ingestion_manager import IngestionManager
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.utils.logger import base_logger as logger

def run_institutional_baseline():
    print("🚀 [IGTR-SOVEREIGN] Starting Institutional Baseline Sync...")
    
    # 1. Setup Environment (Cloud Ready)
    from src.core.database_manager import SovereignDatabaseManager
    db = SovereignDatabaseManager()
    engine = db.engine
    manager = IngestionManager(providers=[YFinanceProvider()])
    
    with Session(engine) as session:
        # 2. Identify the Expanded Universe (Rule 14)
        UNIVERSE_NAME = "SOVEREIGN_94"
        universe = session.query(Universe).filter_by(name=UNIVERSE_NAME).first()
        if not universe:
            print(f"❌ [ERROR] {UNIVERSE_NAME} universe not found. Please run seed script first.")
            return

        instruments = [assoc.instrument for assoc in universe.instruments]
        
        print(f"📡 Processing {len(instruments)} instruments from {UNIVERSE_NAME} for Baseline Sync.")

        # 3. Execute Sync (Rule 4, 7, 8, 12, 13)
        # Passing session to ensure atomic audit persistence
        results = manager.run_institutional_sync(instruments, session=session, environment="hml")
        
        print("\n🏆 Institutional Baseline Expansion Results:")
        print(f"   Universe:    {UNIVERSE_NAME}")
        print(f"   Requested:   {results.get('requested', 0)}")
        print(f"   Captured:    {results.get('captured', 0)}")
        print(f"   Failed (M):  {results.get('failed_mandatory', 0)}")
        print(f"   HDF5 Path:   {results.get('hdf5_path', 'N/A')}")

if __name__ == "__main__":
    run_institutional_baseline()
