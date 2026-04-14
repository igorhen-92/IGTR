import os
import sys
from datetime import datetime, timedelta

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.market import Instrument, Market
from src.repositories.market_data_repo import MarketDataRepository
from src.repositories.market_repo import InstrumentRepository, MarketRepository
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.market_data_service import MarketDataService
from src.utils.execution_context import set_execution_context
from src.utils.logger import base_logger as logger


def run_demo():
    set_execution_context(correlation_id="DEMO-T4-E2E-FLOW")
    logger.info("Initializing T4 Application Layer Demo...")

    load_dotenv()
    db_url = os.getenv("DATABASE_URL", "postgresql+psycopg://igtr_user:igtr_password@localhost:5432/igtr_db")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)

    # Instantiate Repositories and Services
    market_repo = MarketRepository()
    instr_repo = InstrumentRepository()
    md_repo = MarketDataRepository()
    yf_provider = YFinanceProvider()
    md_service = MarketDataService(md_repo, yf_provider)

    with SessionLocal() as session:
        try:
            # 1. Setup Domain Entities (Market & Instrument)
            b3_market = market_repo.get_by_code(session, "B3")
            if not b3_market:
                b3_market = market_repo.create(session, Market(name="B3 Brasil Bolsa Balcao", code="B3"))

            petr4 = instr_repo.get_by_ticker(session, "PETR4")
            if not petr4:
                petr4 = instr_repo.create(session, Instrument(ticker="PETR4", name="Petrobras PN", asset_class="STOCKS", market_id=b3_market.id))

            session.commit()
            logger.info("Domain entities ready.")

            # 2. Ingestion Flow
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=5)

            logger.info("Starting Service Ingestion...")
            inserted = md_service.ingest_historical_data(
                session=session,
                instrument=petr4,
                timeframe="1d",
                start=start_date,
                end=end_date
            )
            session.commit()

            # 3. Read back from DB verification
            logger.info("Verifying persistence...")
            db_bars = md_service.get_historical_data(
                session=session,
                instrument_id=petr4.id,
                timeframe="1d",
                start=start_date,
                end=end_date
            )

            for b in db_bars:
                print(f"[{b.time.date()}] P:{b.close} | VOL:{b.volume}")

            logger.info(f"Demo complete! Expected ~{inserted} bars, retrieved {len(db_bars)} from database.")

        except Exception as e:
            logger.error(f"Demo failed: {e}")
            session.rollback()

if __name__ == "__main__":
    run_demo()
