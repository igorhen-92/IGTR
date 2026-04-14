from datetime import datetime

from sqlalchemy.orm import Session

from src.models.market import Instrument
from src.repositories.market_data_repo import MarketDataRepository
from src.services.ingestion.provider_base import MarketDataProvider
from src.utils.logger import base_logger as logger


class MarketDataService:
    """
    Application service orchestrating market data integration paths.
    Separates the execution layer from models and repositories.
    """
    def __init__(self, repository: MarketDataRepository, provider: MarketDataProvider):
        self.repository = repository
        self.provider = provider

    def ingest_historical_data(
        self,
        session: Session,
        instrument: Instrument,
        timeframe: str,
        start: datetime,
        end: datetime
    ) -> int:
        """
        Orchestrates fetching data from the provider and pushing it to the db wrapper.
        """
        logger.info(f"Initiating ingestion pipeline for {instrument.ticker}...")

        # 1. Fetch unpersisted domain models from provider
        bars = self.provider.fetch_historical_bars(instrument, timeframe, start, end)

        if not bars:
            logger.warning("Ingestion pipeline aborted due to empty dataset.")
            return 0

        # 2. Persist safely avoiding duplicates or transaction leaks
        try:
            self.repository.bulk_create(session, bars)
            # The transaction is typically committed by the caller (UnitOfWork concept),
            # but we guarantee atomic flow here.
            logger.info(f"Ingestion successful. {len(bars)} rows persisted safely.")
            return len(bars)
        except Exception as e:
            logger.error(f"Persistance failed during ingestion pipeline: {e}")
            raise

    def get_historical_data(
        self,
        session: Session,
        instrument_id: int,
        timeframe: str,
        start: datetime,
        end: datetime
    ):
        """
        Reads validated historical data via repository.
        """
        return self.repository.get_by_instrument_timeframe(session, instrument_id, timeframe, start, end)
