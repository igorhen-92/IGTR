import os
import sys
from sqlalchemy import text
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../infra/Config/.env')))
from src.core.database_manager import SovereignDatabaseManager

def create_schemas_and_tables():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # Create schemas if they don't exist
        session.execute(text("CREATE SCHEMA IF NOT EXISTS ai;"))
        session.execute(text("CREATE SCHEMA IF NOT EXISTS ops;"))
        session.execute(text("CREATE SCHEMA IF NOT EXISTS quant;"))
        session.commit()

    # Need to import all models so Base knows about them
    from src.models.setups import Base, AIRequestLog, Setup, SetupVersion, EvolutionHypothesis, EvolutionMutation, EvolutionRejection, EvolutionPromotion, EvolutionVariantReview, EvolutionMetricDelta
    from src.models.ops import ExecutionRealityVsSignal

    # Create all tables (safe because extend_existing is true and create_all is DDL safe)
    Base.metadata.create_all(db.engine)
    print("Todas as tabelas dos schemas ai, ops e quant foram verificadas/criadas com sucesso.")

if __name__ == "__main__":
    create_schemas_and_tables()
