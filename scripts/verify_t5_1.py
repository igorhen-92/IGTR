import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.repositories.market_repo import InstrumentRepository
from src.repositories.market_data_repo import MarketDataRepository
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.market_data_service import MarketDataService
from src.pipelines.ingest_pipeline import MarketIngestPipeline

def verify():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)

    # 1. Run a small pipeline
    print("[*] Running IngestPipeline for PETR4...")
    instr_repo = InstrumentRepository()
    md_repo = MarketDataRepository()
    yf_provider = YFinanceProvider()
    md_service = MarketDataService(md_repo, yf_provider)
    
    with SessionLocal() as session:
        pipeline = MarketIngestPipeline(md_service, instr_repo)
        pipeline.run(session, tickers=["PETR4"])
        session.commit()

    # 2. Verify Persistence in DB
    print("\n[*] Verifying Metadata Persistence in DB...")
    with engine.connect() as conn:
        p_runs = conn.execute(text("SELECT id, pipeline_name, status, correlation_id FROM pipeline_runs ORDER BY id DESC LIMIT 1")).fetchone()
        print(f"[+] Latest PipelineRun: {p_runs}")
        
        t_runs = conn.execute(text(f"SELECT task_name, status FROM task_runs WHERE pipeline_run_id = {p_runs[0]}")).fetchall()
        print(f"[+] TaskRuns for Pipeline {p_runs[0]}:")
        for tr in t_runs:
            print(f"    - {tr}")

    print("\n[+] Verification Complete.")

if __name__ == "__main__":
    verify()
