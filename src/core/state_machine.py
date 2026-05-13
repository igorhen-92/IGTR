import enum
from typing import Optional, Dict, Any
from datetime import datetime

class SetupState(str, enum.Enum):
    CREATED = "CREATED"
    QUEUED = "QUEUED"
    MUTATING = "MUTATING"
    BACKTESTING = "BACKTESTING"
    VALIDATING = "VALIDATING"
    DISCOVERY_PASSED = "DISCOVERY_PASSED"
    AI_REVIEW = "AI_REVIEW"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    PROMOTION_EVALUATING = "PROMOTION_EVALUATING"
    READY_FOR_PROMOTION = "READY_FOR_PROMOTION"
    PROMOTED = "PROMOTED"
    REJECTED = "REJECTED"
    FROZEN = "FROZEN"
    ROLLED_BACK = "ROLLED_BACK"
    ARCHIVED = "ARCHIVED"

class AIVerdict(str, enum.Enum):
    APPROVE_FOR_REVIEW = "APPROVE_FOR_REVIEW"
    REJECT = "REJECT"
    FREEZE_RECOMMENDED = "FREEZE_RECOMMENDED"
    ROLLBACK_RECOMMENDED = "ROLLBACK_RECOMMENDED"
    NEEDS_MORE_DATA = "NEEDS_MORE_DATA"

class TransitionLayerException(Exception):
    pass

class StateMachineEnforcer:
    """
    Singleton to enforce valid state transitions.
    Prohibits implicit or invalid state jumps.
    
    Flow: CREATED → QUEUED → MUTATING → BACKTESTING → VALIDATING
          → DISCOVERY_PASSED → AI_REVIEW → HUMAN_REVIEW
          → PROMOTION_EVALUATING → READY_FOR_PROMOTION → PROMOTED
    
    Any state can → REJECTED (except PROMOTED/FROZEN/ROLLED_BACK/ARCHIVED)
    PROMOTED can → FROZEN or ROLLED_BACK
    Terminal states: REJECTED, FROZEN, ROLLED_BACK → ARCHIVED
    """
    
    VALID_TRANSITIONS = {
        SetupState.CREATED: [SetupState.QUEUED],
        SetupState.QUEUED: [SetupState.MUTATING],
        SetupState.MUTATING: [SetupState.BACKTESTING, SetupState.REJECTED],
        SetupState.BACKTESTING: [SetupState.VALIDATING, SetupState.REJECTED],
        SetupState.VALIDATING: [SetupState.DISCOVERY_PASSED, SetupState.REJECTED],
        SetupState.DISCOVERY_PASSED: [SetupState.AI_REVIEW, SetupState.REJECTED],
        SetupState.AI_REVIEW: [SetupState.HUMAN_REVIEW, SetupState.REJECTED],
        SetupState.HUMAN_REVIEW: [SetupState.PROMOTION_EVALUATING, SetupState.REJECTED],
        SetupState.PROMOTION_EVALUATING: [SetupState.READY_FOR_PROMOTION, SetupState.REJECTED],
        SetupState.READY_FOR_PROMOTION: [SetupState.PROMOTED, SetupState.REJECTED],
        SetupState.PROMOTED: [SetupState.FROZEN, SetupState.ROLLED_BACK],
        SetupState.REJECTED: [SetupState.ARCHIVED],
        SetupState.FROZEN: [SetupState.ARCHIVED],
        SetupState.ROLLED_BACK: [SetupState.ARCHIVED],
        SetupState.ARCHIVED: []
    }

    @staticmethod
    def validate_transition(old_state: SetupState, new_state: SetupState, owner_id: str, reason: str, evidence_ref: Optional[str] = None):
        """
        Validates if a transition is legal.
        Throws TransitionLayerException if constraints are not met.
        """
        if not owner_id:
            raise TransitionLayerException("Transition requires a valid owner_id.")
        if not reason or len(reason.strip()) < 5:
            raise TransitionLayerException("Transition requires a valid reason.")
        
        # Promotion gates require evidence
        if new_state in [SetupState.PROMOTED, SetupState.READY_FOR_PROMOTION, SetupState.PROMOTION_EVALUATING] and not evidence_ref:
            raise TransitionLayerException("Promotion states strictly require an evidence_ref.")
            
        allowed = StateMachineEnforcer.VALID_TRANSITIONS.get(old_state, [])
        if new_state not in allowed:
            raise TransitionLayerException(f"Invalid state transition from {old_state} to {new_state}.")
            
        return True
