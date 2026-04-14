import os
import sys
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.ops import PipelineRun, TaskRun, SignalResult, ScoreResult, AdvisoryResult
from src.repositories.market_repo import InstrumentRepository
from src.repositories.market_data_repo import MarketDataRepository
from src.services.market_data_service import MarketDataService
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.analysis.scoring_engine import ScoringEngine
from src.pipelines.ingest_pipeline import MarketIngestPipeline
from src.pipelines.analysis_pipeline import AnalysisPipeline

def final_audit():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)
    
    print("\n--- FINAL AUDIT T6: EXECUTION & EVIDENCE ---")
    
    with SessionLocal() as session:
        # 1. Setup Infrastructure
        instr_repo = InstrumentRepository()
        md_repo = MarketDataRepository()
        yf_provider = YFinanceProvider()
        md_service = MarketDataService(md_repo, yf_provider)
        scoring_engine = ScoringEngine()
        
        # 2. Ingest
        print("[*] STEP 1: Ingesting data for PETR4 and VALE3...")
        ingest_pl = MarketIngestPipeline(md_service, instr_repo)
        ingest_pl.run(session, tickers=["PETR4", "VALE3"], start=datetime.utcnow()-timedelta(days=35), end=datetime.utcnow())
        session.commit()

        # 3. Analyze
        print("[*] STEP 2: Running Analysis Pipeline...")
        analysis_pl = AnalysisPipeline(md_repo, instr_repo, scoring_engine)
        analysis_pl.run(session, tickers=["PETR4", "VALE3"])
        session.commit()

        # 4. EVIDENCE COLLECTION
        print("\n--- EVIDÊNCIA #1: SIGNAL CODE (TrendSignal) ---")
        print("Lógica: current_price > sma(period=20)")
        
        for ticker in ["PETR4", "VALE3"]:
            instr = instr_repo.get_by_ticker(session, ticker)
            score = session.query(ScoreResult).filter_by(instrument_id=instr.id).order_by(ScoreResult.id.desc()).first()
            advice = session.query(AdvisoryResult).filter_by(instrument_id=instr.id).order_by(AdvisoryResult.id.desc()).first()
            
            print(f"\n[ATYVO: {ticker}]")
            print(f"Score Total: {score.total_score}")
            print(f"Breakdown: {score.breakdown_json}")
            print(f"Conselho: {advice.advice_text}")
            print(f"Rastreabilidade CID: {score.correlation_id}")

        print("\n--- EVIDÊNCIA #2: PERSISTÊNCIA SQL ---")
        sig_count = session.query(SignalResult).count()
        sco_count = session.query(ScoreResult).count()
        print(f"Registros em signal_results: {sig_count}")
        print(f"Registros em score_results: {sco_count}")

if __name__ == "__main__":
    final_audit()
