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
    """Guardia do anti-overfit. Valida métricas a partir da Trade List Real."""
    @staticmethod
    def validate_real_trades(session: Session, run_id: str, trades: list[dict], owner: str):
        if not trades or len(trades) < 5:
            raise RuntimeError(f"[QUANT INTEGRITY] Bloqueado! Amostra insuficiente: {len(trades)} trades reais.")
        
        # Calculates Metrics
        import numpy as np
        pnl_array = np.array([t["net_pnl"] for t in trades])
        wins = len(pnl_array[pnl_array > 0])
        winrate = wins / len(trades)
        
        gross_profit = pnl_array[pnl_array > 0].sum() if wins > 0 else 0
        gross_loss = abs(pnl_array[pnl_array < 0].sum())
        profit_factor = gross_profit / gross_loss if gross_loss != 0 else float('inf')
        
        mean_pnl = np.mean(pnl_array)
        std_pnl = np.std(pnl_array)
        sharpe = (mean_pnl / std_pnl) if std_pnl != 0 else 0
        
        metrics = {
            "trade_list_len": len(trades),
            "winrate": winrate,
            "profit_factor": profit_factor,
            "sharpe": sharpe * np.sqrt(252), # Annualized roughly (if 1D)
            "mean_pnl": mean_pnl
        }
        
        # Save metrics to snapshot
        for k, v in metrics.items():
            snap = SetupMetricSnapshot(
                run_id=run_id,
                metric_name=k,
                metric_value=float(v),
                source_of_truth_hash="REAL_TRADE_LIST_B3"
            )
            session.add(snap)
            
        return metrics

    @staticmethod
    def evaluate_for_promotion(metrics: dict) -> str:
        """Leaderboard Governance: Define se a variante pode subir no Leaderboard."""
        # Se Winrate < 40% ou Sharpe < 0.5 -> OVERFIT_RISK
        if metrics.get("winrate", 0) < 0.40 or metrics.get("sharpe", 0) < 0.5:
            return "OVERFIT_RISK"
            
        # Hard Lock Humano: a máquina NUNCA promove automaticamente.
        return "CANDIDATE_FOR_PROMOTION"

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
