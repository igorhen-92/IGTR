import os
import sys
import time
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.repositories.market_repo import InstrumentRepository
from src.repositories.market_data_repo import MarketDataRepository
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.market_data_service import MarketDataService
from src.pipelines.ingest_pipeline import MarketIngestPipeline
from src.utils.logger import base_logger as logger

# Mocking the provider's fetch method to simulate a transient error on one ticker
class AuditMockProvider(YFinanceProvider):
    def __init__(self):
        super().__init__()
        self.retry_count = 0

    def fetch_historical_bars(self, instrument, timeframe, start, end):
        # We simulate a transient failure only for VALE3 to show retries
        if instrument.ticker == "VALE3" and self.retry_count < 2:
            self.retry_count += 1
            print(f"!!! [MOCK ERROR] Simulating transient network failure for {instrument.ticker}")
            raise ConnectionError("Link offline (Simulated)")
        return super().fetch_historical_bars(instrument, timeframe, start, end)

def audit_proof():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)

    print("\n--- INICIANDO PROVA DE AUDITORIA T5.1 ---")
    
    # 1. Wire components with MOCK provider
    instr_repo = InstrumentRepository()
    md_repo = MarketDataRepository()
    mock_provider = AuditMockProvider()
    md_service = MarketDataService(md_repo, mock_provider)
    
    with SessionLocal() as session:
        pipeline = MarketIngestPipeline(md_service, instr_repo)
        
        # Scenario: 
        # 1. PETR4 (Valid) 
        # 2. INVALID_X (Missing in DB - Soft Fail) 
        # 3. VALE3 (Valid but with transient error to trigger RETRY)
        
        tickers = ["PETR4", "INVALID_X", "VALE3"]
        start = datetime.utcnow() - timedelta(days=1)
        end = datetime.utcnow()
        
        print(f"\n[*] Executando Pipeline para: {tickers}")
        pipeline.run(session, tickers=tickers, start=start, end=end)
        session.commit()

    # 2. Extract evidence from DB
    print("\n--- EVIDÊNCIA DE BANCO DE DADOS (Audit Trail) ---")
    from sqlalchemy import text
    with engine.connect() as conn:
        print("\n[Latest PipelineRun]")
        p_row = conn.execute(text("SELECT id, pipeline_name, status, correlation_id FROM pipeline_runs ORDER BY id DESC LIMIT 1")).fetchone()
        print(f"ID: {p_row[0]} | Name: {p_row[1]} | Status: {p_row[2]} | CID: {p_row[3]}")
        
        print("\n[Granular TaskRuns]")
        t_rows = conn.execute(text(f"SELECT task_name, status, error_message FROM task_runs WHERE pipeline_run_id = {p_row[0]} ORDER BY id ASC")).fetchall()
        for idx, t in enumerate(t_rows):
            print(f"Step {idx+1}: {t[0]} | Status: {t[1]} | Error: {t[2]}")

if __name__ == "__main__":
    audit_proof()
