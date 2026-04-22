import os
import sys

new_models = '''
class SetupTypeRegistry(Base, TimestampMixin):
    """Cadastro de Registry Institucional de Setup Types."""
    __tablename__ = "setup_types_registry"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    type_name: Mapped[str] = mapped_column(String(100), unique=True)
    product: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(500))
    required_libraries: Mapped[Optional[dict]] = mapped_column(JSON)
    required_metrics: Mapped[Optional[dict]] = mapped_column(JSON)

class EvolutionHypothesis(Base, TimestampMixin):
    """Auditoria rigorosa de cada Hipótese gerada pelo LLM."""
    __tablename__ = "evolution_hypotheses"
    __table_args__ = {"schema": "quant", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    variant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("quant.evolution_variants.id"), nullable=True)
    original_hypothesis: Mapped[str] = mapped_column(String(2000))
    proposed_mutation: Mapped[str] = mapped_column(String(2000))
    mutation_reason: Mapped[str] = mapped_column(String(2000))
    delta_result_json: Mapped[Optional[dict]] = mapped_column(JSON)
'''

with open('src/models/setups.py', 'a', encoding='utf-8') as f:
    f.write(new_models)

new_ops = '''
class ExecutionRealityVsSignal(Base, TimestampMixin):
    """Triangulação D+1 tracking execution reality vs ALFA signals."""
    __tablename__ = "execution_reality_vs_signal"
    __table_args__ = {"schema": "ops", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_id: Mapped[str] = mapped_column(String(100), index=True)
    setup_id: Mapped[str] = mapped_column(String(100))
    target_asset: Mapped[str] = mapped_column(String(50))
    signal_entry_price: Mapped[float] = mapped_column(Float)
    real_entry_price: Mapped[Optional[float]] = mapped_column(Float)
    slippage_bps: Mapped[Optional[float]] = mapped_column(Float)
    execution_gap_reason: Mapped[Optional[str]] = mapped_column(String(500))
    is_missed: Mapped[bool] = mapped_column(Boolean, default=False)
'''

with open('src/models/ops.py', 'a', encoding='utf-8') as f:
    f.write(new_ops)

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from src.core.database_manager import SovereignDatabaseManager
db = SovereignDatabaseManager()
from src.models.base import Base

with db.get_session() as s:
    from sqlalchemy import text
    s.execute(text("CREATE SCHEMA IF NOT EXISTS quant"))
    s.execute(text("CREATE SCHEMA IF NOT EXISTS ops"))
    s.commit()
    
Base.metadata.create_all(db.engine)
print('Migrations Applied!')
