from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin

class GovernanceDecision(Base, TimestampMixin):
    """
    Rastreia pareceres sobre aprovação/rejeição de setups ou mudanças de arquitetura.
    """
    __tablename__ = "governance_decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String(50), index=True) # Ex: "setup_version", "architecture"
    entity_id: Mapped[str] = mapped_column(String(100), index=True)
    decision_type: Mapped[str] = mapped_column(String(50)) # Ex: "PROMOTE", "DEMOTE", "REJECT"
    recommendation: Mapped[str] = mapped_column(String(100))
    rationale: Mapped[str] = mapped_column(String(1000))
    decided_by: Mapped[Optional[str]] = mapped_column(String(100))

class SystemChangesLog(Base, TimestampMixin):
    """
    Trilha de auditoria das mudanças paramétricas do sistema.
    """
    __tablename__ = "system_changes_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String(50), index=True)
    entity_id: Mapped[str] = mapped_column(String(100), index=True)
    before_json: Mapped[Optional[dict]] = mapped_column(JSON)
    after_json: Mapped[Optional[dict]] = mapped_column(JSON)
    change_reason: Mapped[str] = mapped_column(String(500))
    changed_by: Mapped[Optional[str]] = mapped_column(String(100))

class ArchitectureDecisionRecord(Base, TimestampMixin):
    """
    Registro formal de decisões arquiteturais do IGTR.
    """
    __tablename__ = "architecture_decision_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200))
    context: Mapped[str] = mapped_column(String(2000))
    decision: Mapped[str] = mapped_column(String(2000))
    consequences: Mapped[str] = mapped_column(String(2000))
    owner: Mapped[Optional[str]] = mapped_column(String(100))
