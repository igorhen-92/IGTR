import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

from src.models import Base
# Import all to ensure they are registered in the metadata before create_all
from src.models import (
    Market, Instrument, Universe, UniverseInstrument, MarketBar,
    PipelineRun, DecisionRun, IngestRun, TaskRun, SignalResult, ScoreResult, AdvisoryResult, ProviderLog, QuoteSnapshot,
    GovernanceDecision, SystemChangesLog, ArchitectureDecisionRecord,
    MetricRegistry, Setup, SetupVersion, SetupRadarBinding, ExecutionConfig, SetupMetric, MetricContract,
    Decision, RankingSnapshot, NonTradeRanking, AssetState, ReportSnapshot, TelegramDelivery, TestRun, ValidationReport,
    Position, ClosedTrade, ExecutionQuality
)

def build_schema():
    load_dotenv('.env')
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL não configurada.")
        return
        
    print(f"Iniciando a sincronização do Schema SQLAlchemy com a nuvem...")
    engine = create_engine(db_url)
    
    try:
        # Create all missing tables in the database
        Base.metadata.create_all(engine)
        print("[OK] SCHEMA RELACIONAL MATERIALIZADO COM SUCESSO (IF NOT EXISTS).")
    except Exception as e:
        print(f"[FAIL] Falha ao materializar schema: {e}")

if __name__ == "__main__":
    build_schema()
