from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, MetaData, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Naming conventions for database constraints
# Follows institutional standards to ensure reproducible schema across providers (Postgres/Timescale)
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

class Base(DeclarativeBase):
    """
    Central Declarative Base for IGTR.
    Incorporates standardized naming conventions.
    """
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

class TimestampMixin:
    """
    Mixin to add created_at and updated_at to all models.
    Essential for auditability.
    """
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=func.now(), # SQLAlchemy-side default for SQLite robustness
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        default=func.now(),
        nullable=False
    )

class GovernanceMixin:
    """
    Mixin to add governance identifiers to critical entities.
    Links records to specific execution contexts.
    """
    correlation_id: Mapped[Optional[str]] = mapped_column(String(50), index=True, nullable=True)
    pipeline_run_id: Mapped[Optional[int]] = mapped_column(Integer, index=True, nullable=True)
    decision_run_id: Mapped[Optional[int]] = mapped_column(Integer, index=True, nullable=True)

class TimeSeriesMixin:
    """
    Preparation for TimescaleDB.
    Ensures primary keys or indices include time components for partitioning.
    """
    # Note: TimescaleDB hypertable conversion usually targets a timestamp column
    # For now, we ensure the 'time' column is present and indexed in inherited models.
    pass

def get_table_args(table_name: str, schema: Optional[str] = None):
    """
    Standardizes table arguments, including schema definitions.
    """
    return {
        "schema": schema,
        "comment": f"IGTR Table: {table_name}"
    }
