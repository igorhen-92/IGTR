from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, get_table_args

class ComponentHealthCheck(Base, TimestampMixin):
    """
    Componente da Reliability Layer (Watchdog).
    Grava evidências de auto-healing, como locks zumbis reestabelecidos.
    """
    __tablename__ = "component_health_checks"
    __table_args__ = get_table_args("component_health_checks", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    component_name: Mapped[str] = mapped_column(String(100), index=True)
    status: Mapped[str] = mapped_column(String(50)) # HEALED, FAILED, OK
    details: Mapped[str] = mapped_column(String(500))

class SystemSnapshot(Base, TimestampMixin):
    """
    Snapshots de segurança para garantir a integridade da fundação 3.0.
    """
    __tablename__ = "system_snapshots"
    __table_args__ = get_table_args("system_snapshots", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_hash: Mapped[str] = mapped_column(String(64), index=True)
    description: Mapped[str] = mapped_column(String(200))

class DataLineage(Base, TimestampMixin):
    """
    Rastreamento do caminho lógico dos dados nas transformações quantitativas.
    """
    __tablename__ = "data_lineage"
    __table_args__ = get_table_args("data_lineage", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_component: Mapped[str] = mapped_column(String(100))
    target_component: Mapped[str] = mapped_column(String(100))
    transformation_type: Mapped[str] = mapped_column(String(100))

class GovernanceDecision(Base, TimestampMixin):
    """
    Rastreia pareceres sobre aprovação/rejeição de setups ou mudanças de arquitetura.
    """
    __tablename__ = "governance_decisions"
    __table_args__ = get_table_args("governance_decisions", "governance")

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
    __table_args__ = get_table_args("system_changes_log", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String(50), index=True)
    entity_id: Mapped[str] = mapped_column(String(100), index=True)
    before_json: Mapped[Optional[dict]] = mapped_column(JSON)
    after_json: Mapped[Optional[dict]] = mapped_column(JSON)
    change_reason: Mapped[str] = mapped_column(String(500))
    changed_by: Mapped[Optional[str]] = mapped_column(String(100))

class ChangeRequest(Base, TimestampMixin):
    """
    Solicitação de alteração da fundação do quant framework feita via Mobile Telegram.
    Pilar principal do Control Plane sem código (No-Code governance).
    """
    __tablename__ = "change_requests"
    __table_args__ = get_table_args("change_requests", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_code: Mapped[str] = mapped_column(String(50), index=True, unique=True)
    requested_by: Mapped[str] = mapped_column(String(100))
    target_scope: Mapped[str] = mapped_column(String(50)) # e.g. 'SETUP_WEIGHT', 'RISK_BUDGET'
    environment_target: Mapped[str] = mapped_column(String(50)) # 'HML', 'PROD'
    proposed_payload: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(50), default="PENDING")

class ChangeRequestReview(Base, TimestampMixin):
    """
    Aprovação ou Rejeição de uma ChangeRequest.
    Garante que toda alteração na nuvem seja justificada.
    """
    __tablename__ = "change_request_reviews"
    __table_args__ = get_table_args("change_request_reviews", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    change_request_id: Mapped[int] = mapped_column(ForeignKey("governance.change_requests.id", ondelete="CASCADE"), index=True)
    reviewed_by: Mapped[str] = mapped_column(String(100))
    decision: Mapped[str] = mapped_column(String(20)) # 'APPROVED', 'REJECTED'
    rationale: Mapped[str] = mapped_column(String(1000))

class ArchitectureDecisionRecord(Base, TimestampMixin):
    """
    Registro formal de decisões arquiteturais do IGTR.
    """
    __tablename__ = "architecture_decision_records"
    __table_args__ = get_table_args("architecture_decision_records", "governance")

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200))
    context: Mapped[str] = mapped_column(String(2000))
    decision: Mapped[str] = mapped_column(String(2000))
    consequences: Mapped[str] = mapped_column(String(2000))
    owner: Mapped[Optional[str]] = mapped_column(String(100))
