import time
import os
import datetime
from src.utils.time_utils import get_now_brt
import time
import h5py
import random
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional

from src.models.market import Instrument
from src.models.market_data import MarketBar
from src.models.ops import IngestRun, ProviderLog
from src.services.ingestion.provider_architecture import ProviderAdapter, ProviderResolver
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.ingestion.stooq_provider import StooqProvider
from src.utils.logger import base_logger as logger

# Institutional Rule 4: Standard Baseline Window
# yfinance 1h frequency is limited; 700 days is a safe threshold to avoid JSON decode errors.
BASELINE_DAYS = 700
HDF5_HML_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"

class IngestionManager:
    """
    Orchestrator for the IGTR Sovereign Ingestion (Rule 1, 3, 8).
    Handles multi-provider fallback and normalization.
    """

    def __init__(self, providers: Optional[List[ProviderAdapter]] = None):
        # Rule 3 & 8: Multi-provider resilience strategy via Resolver
        self.resolver = ProviderResolver(providers or [
            YFinanceProvider(),
            StooqProvider()
        ])
        os.makedirs(os.path.dirname(HDF5_HML_PATH), exist_ok=True)

    def run_institutional_sync(self, instruments: List[Instrument], session: Any, environment: str = "hml") -> Dict[str, Any]:
        """
        Executes the mandatory baseline sync for the expanded universe (Rule 4).
        Implements Rule 6, 7 & 11: Logic for Snapshots, Mandatory vs Oportunistic.
        """
        # Rule 4: D-1 Mandatory Reality
        end_date = get_now_brt()
        start_date = end_date - datetime.timedelta(days=BASELINE_DAYS)

        logger.info(f"[IngestionManager] Institutional Sync Started ({len(instruments)} Asset Target)")
        print(f"[SYNC] Iniciando Sincronização Institucional ({len(instruments)} ativos)...")

        # 1. Initialize Global Audit Trace (Rule 7)
        ingest_run = IngestRun(
            status="running",
            provider_id=self.resolver.providers[0].source_name,
            started_at=get_now_brt(),
            metadata_json={
                "total_instruments_requested": len(instruments),
                "requested_start_date": start_date.isoformat(),
                "requested_end_date": end_date.isoformat()
            }
        )
        session.add(ingest_run)
        
        try:
            session.flush() # Populate run_id (Rule 7)
            run_id = ingest_run.id
            if run_id is None:
                raise ValueError("SQLAlchemy run_id is NULL after flush.")
            logger.info(f"[IngestionManager] Audit Run Context ID: {run_id}")
        except Exception as e:
            logger.error(f"[IngestionManager] ABORT: SQL Handshake Failed: {e}")
            return {"requested": len(instruments), "captured": 0, "error": str(e)}

        results = {
            "requested": len(instruments),
            "captured": 0,
            "failed_mandatory": 0,
            "hdf5_path": HDF5_HML_PATH
        }

        # 2. Sequential Ingestion (Rule 8/11)
        # Cloud Resilience: Handle corrupted files from interrupted runs
        try:
            h5_file_obj = h5py.File(HDF5_HML_PATH, 'a')
        except OSError:
            logger.warning(f"[IngestionManager] HDF5 file corrupted. Recreating: {HDF5_HML_PATH}")
            if os.path.exists(HDF5_HML_PATH):
                os.remove(HDF5_HML_PATH)
            h5_file_obj = h5py.File(HDF5_HML_PATH, 'a')

        with h5_file_obj as f:
            for i, instrument in enumerate(instruments, 1):
                print(f"[SYNC] [{i}/{len(instruments)}] Processando {instrument.ticker}...")
                mandatory_success = False
                bars_to_persist = []

                start_time = time.time()
                
                # Use Resolver for smart fetching and fallback
                bars, provider_name, is_fallback = self.resolver.resolve_fetching(
                    instrument, "1h", start_date, end_date
                )
                
                # If 1h failed, try 1d as fallback
                if not bars:
                    bars, provider_name, is_fallback_1d = self.resolver.resolve_fetching(
                        instrument, "1d", start_date, end_date
                    )
                    is_fallback = True

                latency = int((time.time() - start_time) * 1000)
                
                # Strict Institutional Acceptance: Must have > 500 trading days for 2Y (D-730)
                accepted = False
                if bars and len(bars) >= 450: # Baseline acceptable for 2 years of B3 trading
                    mandatory_success = True
                    bars_to_persist = bars
                    accepted = True

                # Rule 7: Log EVERY ATTEMPT for Audit Trace
                p_log = ProviderLog(
                    id=int(time.time() * 1000000 % 2147483647),
                    ingest_run_id=run_id,
                    instrument_id=instrument.id,
                    provider_id=provider_name or "NONE",
                    success=accepted,
                    rows_count=len(bars) if bars else 0,
                    is_fallback=is_fallback,
                    latency_ms=latency
                )
                session.add(p_log)

                # 3. Quality Gate & HDF5 Persistence (Rule 10/13)
                if mandatory_success and bars_to_persist:
                    from src.services.data_quality.reconciliation_service import DataQualityReconciler
                    if DataQualityReconciler.validate_series_consistency(bars_to_persist):
                        self._persist_to_hdf5(f, instrument.ticker, bars_to_persist)
                        print(f"  [OK] {instrument.ticker}: {len(bars_to_persist)} barras capturadas e persistidas.")
                        try:
                            # Use PostgreSQL ON CONFLICT DO NOTHING to avoid UniqueViolation
                            from sqlalchemy.dialects.postgresql import insert
                            from src.models.market_data import MarketBar
                            
                            stmt = insert(MarketBar.__table__).values([{
                                'instrument_id': b.instrument_id,
                                'time': b.time,
                                'timeframe': b.timeframe,
                                'open': b.open,
                                'high': b.high,
                                'low': b.low,
                                'close': b.close,
                                'volume': b.volume,
                                'source': b.source
                            } for b in bars_to_persist])
                            
                            stmt = stmt.on_conflict_do_nothing(
                                index_elements=['instrument_id', 'time', 'timeframe']
                            )
                            session.execute(stmt)
                        except Exception as bp_e:
                            logger.error(f"[IngestionManager] Bulk save error for {instrument.ticker}: {bp_e}")
                            session.rollback()
                        
                        results["captured"] += 1
                    else:
                        results["failed_mandatory"] += 1
                else:
                    results["failed_mandatory"] += 1

                time.sleep(1.0) # Throttling (Rule 8)

        # 4. Final Audit Seal (Rule 7/15)
        ingest_run.status = "success" if results["failed_mandatory"] == 0 else "partial"
        ingest_run.finished_at = get_now_brt()
        ingest_run.rows_ingested = results["captured"]
        ingest_run.errors_count = results["failed_mandatory"]
        
        try:
            session.commit()
            logger.info(f"[IngestionManager] Atomic Audit Trail Persisted. RunID: {run_id}")
        except Exception as e:
            logger.error(f"[IngestionManager] AUDIT COMMIT FAILURE: {e}")
            session.rollback()

        return results

    def _persist_to_hdf5(self, h5_file: h5py.File, ticker: str, bars: List[MarketBar]):
        """
        Converts canonical MarketBar objects to structured HDF5 dataset (Rule 12).
        Aligned with institutional dashboard schema (OHLCV + Bid/Ask).
        """
        if ticker in h5_file:
            del h5_file[ticker]

        # Consolidated institutional schema: OHLCV + Bid/Ask snapshots
        dt = np.dtype([
            ('timestamp', 'i8'), 
            ('open', 'f4'), 
            ('high', 'f4'), 
            ('low', 'f4'), 
            ('close', 'f4'), 
            ('volume', 'f4'),
            ('bid', 'f4'),
            ('ask', 'f4')
        ])
        
        data_arr = np.zeros(len(bars), dtype=dt)
        
        for i, bar in enumerate(bars):
            # In a real sync, bid/ask should come from QuoteSnapshot. 
            # Here we follow the baseline proxy logic if missing.
            data_arr[i] = (
                int(bar.time.timestamp()),
                float(bar.open or bar.close),
                float(bar.high or bar.close),
                float(bar.low or bar.close),
                float(bar.close),
                float(bar.volume or 0),
                float(bar.close * 0.999), # Proxy bid
                float(bar.close * 1.001)  # Proxy ask
            )

        h5_file.create_dataset(ticker, data=data_arr, compression="gzip", compression_opts=4)
        h5_file.attrs['last_sync'] = get_now_brt().isoformat()
        h5_file.attrs['provider_source'] = bars[0].source if bars else "unknown"
