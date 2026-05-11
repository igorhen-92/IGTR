from sqlalchemy.orm import Session
from datetime import datetime, timezone
import uuid
from src.core.state_machine import SetupState, StateMachineEnforcer, TransitionLayerException
from src.models.wave1 import SetupStateTransition, SetupFreezeEvent, SetupRollbackEvent, SetupVersion, SetupLineage
from src.core.wave1_orchestrator import Wave1EventBus

class Wave1TransitionEnforcer:
    """
    Camada soberana que impossibilita bypass de estados,
    garante geração de logs de transição e orquestra Freeze/Rollback Reais.
    """
    
    @staticmethod
    def force_transition(session: Session, version: SetupVersion, new_state: SetupState, reason: str, owner_id: str, evidence_ref: str = None):
        # Valida via Singleton estrito
        StateMachineEnforcer.validate_transition(version.status, new_state, owner_id, reason, evidence_ref)
        
        # Registra a transição no banco
        transition = SetupStateTransition(
            version_id=version.version_id,
            old_state=version.status,
            new_state=new_state,
            reason=reason,
            evidence_ref=evidence_ref,
            owner_id=owner_id
        )
        session.add(transition)
        
        # Atualiza o modelo original
        version.status = new_state
        
        # Event Bus
        Wave1EventBus.publish(
            session, f"setup.transitioned_to_{new_state.value.lower()}", "N/A", 
            {"version_id": version.version_id, "reason": reason}
        )

    @staticmethod
    def execute_freeze(session: Session, version: SetupVersion, trigger_metric: str, trigger_value: str, owner_id: str, evidence_ref: str):
        """Congela um setup em produção."""
        Wave1TransitionEnforcer.force_transition(session, version, SetupState.FROZEN, f"Frozen by {trigger_metric}={trigger_value}", owner_id, evidence_ref)
        
        freeze_evt = SetupFreezeEvent(
            version_id=version.version_id,
            trigger_metric=trigger_metric,
            trigger_value=trigger_value,
            owner_id=owner_id
        )
        session.add(freeze_evt)
        
        Wave1EventBus.publish(
            session, "setup.frozen", "N/A", 
            {"version_id": version.version_id, "metric": trigger_metric}
        )

    @staticmethod
    def execute_rollback(session: Session, child_version: SetupVersion, reason: str, owner_id: str, evidence_ref: str):
        """Reverte uma versão filha instável, retornando para a pai."""
        if not child_version.parent_version_id:
            raise TransitionLayerException("Cannot rollback an orphan version.")
            
        Wave1TransitionEnforcer.force_transition(session, child_version, SetupState.ROLLED_BACK, reason, owner_id, evidence_ref)
        
        # Acha a Lineage e apaga logicamente
        lineage = session.query(SetupLineage).filter_by(child_version_id=child_version.version_id).first()
        if lineage:
            lineage.deleted_at = datetime.now(timezone.utc)
            
        rollback_evt = SetupRollbackEvent(
            reverted_version_id=child_version.version_id,
            target_version_id=child_version.parent_version_id,
            reason=reason,
            evidence_ref=evidence_ref,
            owner_id=owner_id
        )
        session.add(rollback_evt)
        
        Wave1EventBus.publish(
            session, "setup.rollbacked", "N/A", 
            {"reverted": child_version.version_id, "target": child_version.parent_version_id}
        )
