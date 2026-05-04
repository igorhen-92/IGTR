import os
import logging
from sqlalchemy import create_engine, Column, String, Float, Integer, JSON
from sqlalchemy.orm import declarative_base, sessionmaker
from igtr_core.schemas import VariantRegistry

logger = logging.getLogger(__name__)

Base = declarative_base()

class VariantModel(Base):
    __tablename__ = "evolution_variants"
    
    variant_id = Column(String, primary_key=True)
    run_id = Column(String, index=True)
    policy_hash = Column(String)
    status = Column(String)
    metrics_dsr = Column(Float)
    metrics_wr = Column(Float)
    metrics_trades = Column(Integer)
    ai_request_log = Column(String)
    full_metrics = Column(JSON)

# We use connection pool kwargs previously defined to avoid Supabase connection leaks
_engine = None
_SessionFactory = None

def _get_engine():
    global _engine
    if _engine is None:
        db_url = os.environ.get("SUPABASE_URL", "sqlite:///igtr_local.db")
        # If it's the real supabase pooler, it should look like postgresql://postgres.xxxx:[YOUR-PASSWORD]@aws-0-sa-east-1.pooler.supabase.com:6543/postgres
        
        # Connection leak prevention strategy:
        # pool_size=5, max_overflow=10, pool_pre_ping=True
        connect_args = {}
        if db_url.startswith("sqlite"):
            connect_args = {"check_same_thread": False}
            _engine = create_engine(db_url, connect_args=connect_args)
        else:
            _engine = create_engine(
                db_url, 
                pool_size=5, 
                max_overflow=10, 
                pool_timeout=30, 
                pool_pre_ping=True
            )
        
        Base.metadata.create_all(_engine)
    return _engine

def get_session():
    global _SessionFactory
    if _SessionFactory is None:
        engine = _get_engine()
        _SessionFactory = sessionmaker(bind=engine)
    return _SessionFactory()

def save_variant_to_db(registry: VariantRegistry):
    session = get_session()
    try:
        metrics = registry.metrics
        model = VariantModel(
            variant_id=registry.variant_id,
            run_id=registry.run_id,
            policy_hash=registry.policy_hash,
            status=registry.status,
            metrics_dsr=metrics.dsr if metrics else 0.0,
            metrics_wr=metrics.win_rate if metrics else 0.0,
            metrics_trades=metrics.total_trades if metrics else 0,
            ai_request_log=registry.ai_request_log,
            full_metrics=metrics.model_dump() if metrics else {}
        )
        # Using merge allows UPSERT-like behavior based on PK
        session.merge(model)
        session.commit()
    except Exception as e:
        logger.error(f"Failed to save variant to DB: {e}")
        session.rollback()
    finally:
        session.close()
