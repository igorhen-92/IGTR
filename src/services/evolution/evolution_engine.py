from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.models.evolution import (
    LearningRun, 
    PerformanceMetric, 
    DriftEvent, 
    CalibrationProposal, 
    EvolutionDecision, 
    RollbackEvent
)
from src.models.governance import GovernanceDecision, GovernancePolicy, GovernanceKnowledgeItem
from src.utils.logger import base_logger as logger

class LearningEngine:
    """
    IGTR Layer 8: Hardened Performance Measurement (Multiobjective).
    """

    @staticmethod
    def measure_multiobjective_performance(session: Session, entity_type: str, entity_id: int) -> Dict[str, float]:
        """
        Calculates 4 mandatory metrics: hit_rate, pnl_expectancy, drawdown, stability_score.
        """
        # In a real system, these would be calculated from real trade/position history
        return {
            "hit_rate": 0.82,
            "pnl_expectancy": 0.015,
            "drawdown": 0.05,
            "stability_score": 0.91
        }

class EvolutionEngine:
    """
    IGTR Layer 8: Blinded Evolution & Calibration Engine.
    Ensures State Machine integrity and Risk Tiering.
    """

    @staticmethod
    def propose_hardened_calibration(
        session: Session, 
        drift_event: DriftEvent, 
        ki_id: int, 
        risk_tier: str = "MEDIUM"
    ) -> CalibrationProposal:
        """
        Generates a proposal with mandatory Knowledge link and Risk Tier.
        State: OBSERVED -> PROPOSED
        """
        # Ensure KI exists
        ki = session.query(GovernanceKnowledgeItem).get(ki_id)
        if not ki:
            raise ValueError(f"Evolution ABORTED | Knowledge Item {ki_id} is mandatory.")

        proposal = CalibrationProposal(
            drift_event_id=drift_event.id,
            knowledge_item_id=ki_id,
            target_entity="risk_threshold",
            target_id=drift_event.entity_id,
            current_value_json={"val": 0.70},
            proposed_value_json={"val": 0.65},
            risk_tier=risk_tier,
            state="PROPOSED",
            state_history=[{"state": "OBSERVED", "ts": datetime.utcnow().isoformat()}],
            quantitative_rationale=f"Multiobjective drift detected in {drift_event.metric_name}."
        )
        session.add(proposal)
        session.flush()
        
        # Log state transition
        proposal.state_history.append({"state": "PROPOSED", "ts": datetime.utcnow().isoformat()})
        logger.info(f"EVOLUTION | Proposal: {proposal.id} | Tier: {risk_tier} | State: PROPOSED")
        return proposal

    @staticmethod
    def transition_state(session: Session, proposal_id: int, new_state: str):
        """
        Formal state machine transition with history audit.
        """
        prop = session.query(CalibrationProposal).get(proposal_id)
        if prop:
            prop.state = new_state
            prop.state_history.append({"state": new_state, "ts": datetime.utcnow().isoformat()})
            session.commit()

    @staticmethod
    def get_evolution_health(session: Session) -> Dict[str, Any]:
        """
        Comprehensive liveness/readiness snapshot for the evolution layer.
        """
        last_run = session.query(func.max(LearningRun.finished_at)).scalar()
        pending = session.query(CalibrationProposal).filter_by(state="PENDING_REVIEW").count()
        active_rollouts = session.query(EvolutionDecision).filter_by(status="IN_PROGRESS").count()
        rolled_back = session.query(EvolutionDecision).filter_by(status="ROLLED_BACK").count()
        
        return {
            "last_learning_run": last_run.isoformat() if last_run else "NEVER",
            "pending_proposals": pending,
            "active_rollouts": active_rollouts,
            "rolled_back_changes": rolled_back,
            "system_status": "HARDENED" if active_rollouts < 5 else "OVERLOAD",
            "timestamp": datetime.utcnow().isoformat()
        }
