from typing import Optional

from sqlalchemy.orm import Session

from src.models.market import Instrument, Market
from src.repositories.base import BaseRepository


class MarketRepository(BaseRepository[Market]):
    """
    Repository for Market abstraction (e.g., B3, NASDAQ).
    """
    def __init__(self):
        super().__init__(Market)

    def get_by_code(self, session: Session, code: str) -> Optional[Market]:
        return session.query(self.model).filter(self.model.code == code).first()


class InstrumentRepository(BaseRepository[Instrument]):
    """
    Repository for tradable instruments (e.g., PETR4).
    """
    def __init__(self):
        super().__init__(Instrument)

    def get_by_ticker(self, session: Session, ticker: str) -> Optional[Instrument]:
        return session.query(self.model).filter(self.model.ticker == ticker).first()
