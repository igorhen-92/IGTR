import logging
from sqlalchemy.orm import Session
from src.models.wave1 import SetupMetricSnapshot, SetupEvidenceRegistry, SetupVersion
from src.core.wave1_orchestrator import Wave1EventBus

logger = logging.getLogger(__name__)

class IGTRDevelopmentGatekeeperAgent:
    """Bloqueia implementação sem teste, evidência e deploy validado."""
    @staticmethod
    def block_if_no_evidence(task_completed: bool, deploy_live: bool):
        if not task_completed or not deploy_live:
            raise RuntimeError("[GATEKEEPER] Bloqueado! Não há Evidência viva ou Deploy não está LIVE.")
        return True

class IGTRRenderRealityAgent:
    """Garante que nada seja aceito apenas localmente."""
    @staticmethod
    def audit_reality(deploy_id: str, status: str):
        if status.lower() != "live":
            raise RuntimeError(f"[RENDER REALITY] Deploy {deploy_id} não está LIVE. Status: {status}")
        return True

class IGTRQuantIntegrityAgent:
    """Guardia do anti-overfit. Valida métricas e bloqueia se não houver Trade List."""
    @staticmethod
    def validate_metrics(session: Session, run_id: str, metrics: dict, owner: str):
        if "trade_list_len" not in metrics or metrics["trade_list_len"] <= 0:
            raise RuntimeError("[QUANT INTEGRITY] Bloqueado! Nenhuma Trade List associada às métricas.")
        
        # Save metrics to snapshot
        for k, v in metrics.items():
            snap = SetupMetricSnapshot(
                run_id=run_id,
                metric_name=k,
                metric_value=float(v),
                source_of_truth_hash="MOCK_TRADE_LIST_HASH"
            )
            session.add(snap)
        
        # Return approval if sharpe is somewhat decent
        sharpe = metrics.get("sharpe", 0.0)
        return sharpe >= 1.0

class IGTREvidenceCustodianAgent:
    """Garante que toda ação crítica gere evidência persistida."""
    @staticmethod
    def persist_evidence(session: Session, version_id: str, markdown_content: str) -> str:
        evidence = SetupEvidenceRegistry(
            version_id=version_id,
            markdown_content=markdown_content,
            status="CREATED"
        )
        session.add(evidence)
        session.flush()
        
        Wave1EventBus.publish(session, "setup.evidence.persisted", "N/A", {"evidence_id": evidence.evidence_id})
        return evidence.evidence_id
