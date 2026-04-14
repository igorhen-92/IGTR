from datetime import datetime
from typing import List

from sqlalchemy.orm import Session

from src.models.market_data import MarketBar
from src.repositories.base import BaseRepository


class MarketDataRepository(BaseRepository[MarketBar]):
    """
    Repository for historical and realtime price data (OHLCV).
    """
    def __init__(self):
        super().__init__(MarketBar)

    def bulk_create(self, session: Session, bars: List[MarketBar]) -> List[MarketBar]:
        """
        Fast bulk insert without returning objects individually for performance.
        Useful for hydrating large slices of OHLCV data.
        """
        session.bulk_save_objects(bars)
        session.flush()
        return bars

    def get_by_instrument_timeframe(
        self, session: Session, instrument_id: int, timeframe: str, start_time: datetime, end_time: datetime
    ) -> List[MarketBar]:
        return (
            session.query(self.model)
            .filter(
                self.model.instrument_id == instrument_id,
                self.model.timeframe == timeframe,
                self.model.time >= start_time,
                self.model.time <= end_time
            )
            .order_by(self.model.time.asc())
            .all()
        )
