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
    
    print("\n--- INICIANDO PROVA TÉCNICA T6 (REVISADA) ---")
    
    with SessionLocal() as session:
        instr_repo = InstrumentRepository()
        md_repo = MarketDataRepository()
        scoring_engine = ScoringEngine()
        pipeline = AnalysisPipeline(md_repo, instr_repo, scoring_engine)
        
        tickers = ["PETR4", "VALE3"]
        print(f"[*] Processando: {tickers}")
        pipeline.run(session, tickers=tickers)
        session.commit()

        # 1. Fetching Evidence for PETR4
        petr4 = instr_repo.get_by_ticker(session, "PETR4")
        latest_score = session.query(ScoreResult).filter_by(instrument_id=petr4.id).order_by(ScoreResult.id.desc()).first()
        latest_advice = session.query(AdvisoryResult).filter_by(instrument_id=petr4.id).order_by(AdvisoryResult.id.desc()).first()
        latest_signals = session.query(SignalResult).filter_by(instrument_id=petr4.id, pipeline_run_id=latest_score.pipeline_run_id).all()

        print(f"\n[EVIDÊNCIA PETR4]")
        print(f"Total Score: {latest_score.total_score}")
        print(f"Breakdown: {latest_score.breakdown_json}")
        print(f"Parecer (Conselho): {latest_advice.advice_text}")
        print(f"Consistente: {latest_advice.is_consistent}")
        
        for sig in latest_signals:
            print(f"  - Signal: {sig.signal_name} | Value: {sig.value} | Exp: {sig.explanation}")

        # 2. Fetching Evidence for VALE3 (Weak case)
        vale3 = instr_repo.get_by_ticker(session, "VALE3")
        v_score = session.query(ScoreResult).filter_by(instrument_id=vale3.id).order_by(ScoreResult.id.desc()).first()
        v_advice = session.query(AdvisoryResult).filter_by(instrument_id=vale3.id).order_by(AdvisoryResult.id.desc()).first()
        
        print(f"\n[EVIDÊNCIA VALE3]")
        print(f"Total Score: {v_score.total_score}")
        print(f"Parecer (Conselho): {v_advice.advice_text}")

        print(f"\n[RASTREABILIDADE]")
        print(f"Correlation ID: {latest_score.correlation_id}")
        print(f"Pipeline Run ID: {latest_score.pipeline_run_id}")

if __name__ == "__main__":
    run_proof()
