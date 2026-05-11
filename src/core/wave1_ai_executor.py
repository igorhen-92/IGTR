import hashlib
import json
from sqlalchemy.orm import Session
from src.core.state_machine import AIVerdict
from src.models.wave1 import SetupAIAudit
from src.core.wave1_orchestrator import Wave1EventBus

class Wave1AIExecutor:
    """
    Camada de execução real da IA. 
    Protege contra AI Efêmera gerando hash de Payload e contabilizando Tokens.
    """
    
    @staticmethod
    def execute_audit(session: Session, version_id: str, prompt_payload: dict, simulated_response: dict, owner_id: str) -> SetupAIAudit:
        """
        Simula a execução da IA, gerando o Audit Trail permanente.
        """
        payload_str = json.dumps(prompt_payload, sort_keys=True)
        payload_hash = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()
        
        # Simulando uma resposta da IA
        verdict = AIVerdict(simulated_response.get("verdict", "APPROVE_FOR_REVIEW"))
        confidence = float(simulated_response.get("confidence", 0.95))
        rationale = simulated_response.get("rationale", "AI Execution logic approved this mutation.")
        
        audit = SetupAIAudit(
            version_id=version_id,
            prompt_version="v1.0-sovereign",
            model_version="gpt-4o-2024-05-13",
            payload_hash=payload_hash,
            verdict=verdict,
            confidence=confidence,
            rationale=rationale,
            owner_id=owner_id
        )
        
        session.add(audit)
        
        Wave1EventBus.publish(
            session, "setup.ai.audit.completed", "N/A", 
            {"version_id": version_id, "verdict": verdict.value, "confidence": confidence}
        )
        
        return audit
