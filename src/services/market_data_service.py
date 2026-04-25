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
            
        # --- DQS INSTRUÇÃO ZERO: Validação Matemática de OHLCV ---
        try:
            import pandas as pd
            from src.core.data.dqs_validator import DQSValidator
            df = pd.DataFrame([{
                'timestamp': b.timestamp, 'open': b.open, 'high': b.high, 
                'low': b.low, 'close': b.close, 'volume': b.volume
            } for b in bars])
            if 'timestamp' in df.columns:
                df.set_index('timestamp', inplace=True)
                
            validator = DQSValidator()
            dqs_res = validator.validate_dataset(df, instrument.ticker)
            
            if dqs_res.get("status") == "UNTRUSTED_DATA":
                logger.error(f"DQS VETO na Ingestao de {instrument.ticker}: {dqs_res.get('reason')}")
                raise ValueError(f"DQS UNTRUSTED_DATA: {dqs_res.get('reason')}")
        except Exception as dqs_e:
            if "DQS UNTRUSTED_DATA" in str(dqs_e):
                raise
            logger.warning(f"Erro ao processar validacao DQS (ignorando e assumindo risco): {dqs_e}")
        # ---------------------------------------------------------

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
