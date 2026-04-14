import argparse
import os
import sys
from datetime import datetime, timedelta

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipelines.ingest_pipeline import MarketIngestPipeline
from src.pipelines.process_pipeline import DataProcessingPipeline
from src.pipelines.analysis_pipeline import AnalysisPipeline
from src.repositories.market_data_repo import MarketDataRepository
from src.repositories.market_repo import InstrumentRepository
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.market_data_service import MarketDataService
from src.services.analysis.scoring_engine import ScoringEngine
from src.utils.logger import base_logger as logger


def main():
    parser = argparse.ArgumentParser(description="IGTR Pipeline Optimizer CLI")
    parser.add_argument("--pipeline", choices=["ingest", "process", "analysis"], required=True)
    parser.add_argument("--tickers", nargs="+", help="Tickers to process (ingest only)")
    parser.add_argument("--days", type=int, default=7, help="Days of history")

    args = parser.parse_args()

    load_dotenv()
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)

    # 1. Wire Infrastrcture
    instr_repo = InstrumentRepository()
    md_repo = MarketDataRepository()
    yf_provider = YFinanceProvider()
    md_service = MarketDataService(md_repo, yf_provider)

    with SessionLocal() as session:
        try:
            if args.pipeline == "ingest":
                pipeline = MarketIngestPipeline(md_service, instr_repo)
                start = datetime.utcnow() - timedelta(days=args.days)
                end = datetime.utcnow()

                logger.info(f"Target Tickers: {args.tickers}")
                pipeline.run(session, tickers=args.tickers, start=start, end=end)

            elif args.pipeline == "process":
                pipeline = DataProcessingPipeline(md_repo)
                # Fetch ids for all instruments as a simple list to process
                all_instr = instr_repo.get_all(session)
                ids = [i.id for i in all_instr]
                pipeline.run(session, instrument_ids=ids)

            elif args.pipeline == "analysis":
                scoring_engine = ScoringEngine()
                pipeline = AnalysisPipeline(md_repo, instr_repo, scoring_engine)
                logger.info(f"Target Tickers for Analysis: {args.tickers if args.tickers else 'ALL'}")
                pipeline.run(session, tickers=args.tickers)

            session.commit()
            logger.info("Pipeline Execution Batch Committed.")

        except Exception as e:
            logger.error(f"Execution Error: {e}")
            session.rollback()

if __name__ == "__main__":
    main()
