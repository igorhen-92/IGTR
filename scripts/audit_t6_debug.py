import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.ops import SignalResult, ScoreResult, AdvisoryResult
from src.repositories.market_repo import InstrumentRepository
from src.repositories.market_data_repo import MarketDataRepository
from src.services.analysis.scoring_engine import ScoringEngine
from src.pipelines.analysis_pipeline import AnalysisPipeline

def run_proof():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)
    
    print("\n--- INICIANDO PROVA TÉCNICA T6 (DEBUG) ---")
    
    with SessionLocal() as session:
        instr_repo = InstrumentRepository()
        md_repo = MarketDataRepository()
        scoring_engine = ScoringEngine()
        pipeline = AnalysisPipeline(md_repo, instr_repo, scoring_engine)
        
        tickers = ["PETR4", "VALE3"]
        pipeline.run(session, tickers=tickers)
        session.commit()

        # Evidence for PETR4
        petr4 = instr_repo.get_by_ticker(session, "PETR4")
        latest_score = session.query(ScoreResult).filter_by(instrument_id=petr4.id).order_by(ScoreResult.id.desc()).first()
        
        print(f"\n[DEBUG] ScoreResult Type: {type(latest_score)}")
        print(f"[DEBUG] ScoreResult Attributes: {[a for a in dir(latest_score) if not a.startswith('_')]}")

        cid = getattr(latest_score, 'correlation_id', 'N/A')
        pr_id = getattr(latest_score, 'pipeline_run_id', 'N/A')
        
        print(f"\n[EVIDÊNCIA PETR4]")
        print(f"Total Score: {latest_score.total_score}")
        print(f"Correlation ID: {cid}")
        print(f"Breakdown: {latest_score.breakdown_json}")

        advice = session.query(AdvisoryResult).filter_by(instrument_id=petr4.id).order_by(AdvisoryResult.id.desc()).first()
        if advice:
            print(f"Parecer (Conselho): {advice.advice_text}")
            print(f"Consistente: {advice.is_consistent}")
        
        # Signals
        sigs = session.query(SignalResult).filter_by(instrument_id=petr4.id, pipeline_run_id=pr_id).all()
        for sig in sigs:
            print(f"  - Signal: {sig.signal_name} | Value: {sig.value} | Exp: {sig.explanation}")

if __name__ == "__main__":
    run_proof()
