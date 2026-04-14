from datetime import datetime
from typing import Any, Dict

from sqlalchemy.orm import Session

from src.pipelines.base import BasePipeline
from src.repositories.market_repo import InstrumentRepository
from src.services.market_data_service import MarketDataService
from src.utils.logger import base_logger as logger
from src.models.ops import TaskRun


class MarketIngestPipeline(BasePipeline):
    """
    Orchestrates batch ingestion of instruments for a given market/list.
    Implements fault isolation: one ticker failing doesn't stop the rest.
    """
    def __init__(self, service: MarketDataService, instrument_repo: InstrumentRepository):
        super().__init__(name="MarketIngest")
        self.service = service
        self.instrument_repo = instrument_repo

    def _execute(self, session: Session, pipeline_run_id: int, **kwargs) -> Dict[str, Any]:
        """
        Executes batch ingestion for a provided list of tickers or market code.
        """
        tickers = kwargs.get("tickers", [])
        timeframe = kwargs.get("timeframe", "1d")
        start = kwargs.get("start", datetime.utcnow())
        end = kwargs.get("end", datetime.utcnow())

        results = {
            "total": len(tickers),
            "success": 0,
            "failed": 0,
            "details": []
        }

        logger.info(f"Starting batch ingestion for {len(tickers)} tickers. Timeframe: {timeframe}")

        for ticker in tickers:
            # Create a TaskRun record for this specific ticker
            task_run = TaskRun(
                pipeline_run_id=pipeline_run_id,
                task_name=f"Ingest {ticker}",
                status="running"
            )
            session.add(task_run)
            session.flush()

            try:
                # 1. Resolve Instrument
                instr = self.instrument_repo.get_by_ticker(session, ticker)
                if not instr:
                    logger.warning(f"Instrument {ticker} not found in database. Skipping.")
                    task_run.status = "fail"
                    task_run.error_message = "Instrument not found"
                    results["failed"] += 1
                    continue

                # 2. Trigger individual service ingestion
                count = self.service.ingest_historical_data(
                    session=session,
                    instrument=instr,
                    timeframe=timeframe,
                    start=start,
                    end=end
                )

                task_run.status = "success"
                task_run.metadata_json = {"bars_saved": count}
                results["success"] += 1
                results["details"].append({"ticker": ticker, "count": count, "status": "OK"})

            except Exception as e:
                # FAULT ISOLATION: Catch and log, but don't re-raise to keep loop going
                logger.error(f"Failed to ingest {ticker} during pipeline: {e}")
                task_run.status = "fail"
                task_run.error_message = str(e)[:1000]
                results["failed"] += 1
                results["details"].append({"ticker": ticker, "error": str(e), "status": "FAIL"})
                session.rollback() # Rollback only the failed instrument's transaction part
                
                # Religar a session se o rollback fechar a transação de forma que impeça novos flushs
                # (SQLAlchemy session.rollback() mantém a session aberta)

        logger.info(f"Batch ingestion finished. Success: {results['success']}, Failed: {results['failed']}")
        return results
