import os
import sys
from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.market import Instrument
from src.repositories.market_data_repo import MarketDataRepository
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.market_data_service import MarketDataService
from src.utils.execution_context import set_execution_context
from src.utils.logger import base_logger as logger


def test_failures():
    set_execution_context(correlation_id="AUDIT-FAILURE-TEST")
    logger.info("Starting Failure Scenarios Audit...")

    # Scenario 1: Invalid Ticker (Provider returns empty)
    logger.info("Scenario 1: Invalid Ticker")
    yf_provider = YFinanceProvider()
    md_repo = MarketDataRepository()
    md_service = MarketDataService(md_repo, yf_provider)

    fake_instr = Instrument(id=999, ticker="INVALID_TICKER_X", asset_class="STOCKS")
    try:
        # We don't need a real session for the fetch part
        md_service.ingest_historical_data(None, fake_instr, "1d", datetime.utcnow()-timedelta(days=1), datetime.utcnow())
    except Exception as e:
        logger.error(f"Caught expected failure in Scenario 1: {e}")

    # Scenario 2: DB Connection Error
    logger.info("Scenario 2: DB Connection Error")
    bad_engine = create_engine("postgresql+psycopg://wrong_user:wrong_pass@localhost:5432/wrong_db")
    BadSession = sessionmaker(bind=bad_engine)

    try:
        with BadSession() as session:
            # This should fail on some operation
            md_repo.get_all(session)
    except Exception as e:
        logger.error(f"Caught expected failure in Scenario 2 (DB): {e}")

if __name__ == "__main__":
    test_failures()
