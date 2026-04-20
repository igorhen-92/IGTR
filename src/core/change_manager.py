import uuid
import logging
from typing import Optional, Dict, Any

from src.core.database_manager import SovereignDatabaseManager
from src.models.governance import ChangeRequest, ChangeRequestReview

logger = logging.getLogger("ChangeManager")
logger.setLevel(logging.INFO)

class ChangeManager:
    """
    Control Plane para o IGTR Blueprint 3.0.
    Responsável por reger a governança de alterações (Mobile/Telegram) de parâmetros
    (Setups, Risco, Capital) operando estritamente sobre o PostgreSQL.
    """
    
    def __init__(self):
        self.db = SovereignDatabaseManager()
        
    def submit_change_request(self, requester: str, target_scope: str, env: str, payload: Dict[str, Any]) -> str:
        """
        Gera um pedido de alteração operacional e registra no schema `governance`.
        RETORNA: código único de revisão `CR-<id>`.
        """
        request_code = f"CR-{uuid.uuid4().hex[:8].upper()}"
        
        with self.db.get_session() as session:
            try:
                cr = ChangeRequest(
                    request_code=request_code,
                    requested_by=requester,
                    target_scope=target_scope.upper(),
                    environment_target=env.upper(),
                    proposed_payload=payload,
                    status="PENDING"
                )
                session.add(cr)
                session.commit()
                logger.info(f"ChangeRequest {request_code} submetida por {requester}. Escopo: {target_scope}")
                return request_code
            except Exception as e:
                logger.error(f"Failed to submit ChangeRequest: {e}")
                raise e

    def _process_review(self, request_code: str, reviewer: str, rationale: str, decision: str) -> bool:
        """
        Motor interno de decisão. Grava no ChangeRequestReview e propaga para ChangeRequest.
        """
        with self.db.get_session() as session:
            try:
                # Find pending request
                cr = session.query(ChangeRequest).filter(
                    ChangeRequest.request_code == request_code,
                    ChangeRequest.status == "PENDING"
                ).first()
                
                if not cr:
                    logger.warning(f"ChangeRequest {request_code} não encontrada ou já processada.")
                    return False
                
                # Update status
                cr.status = decision
                
                # Materialize Review
                review = ChangeRequestReview(
                    change_request_id=cr.id,
                    reviewed_by=reviewer,
                    decision=decision,
                    rationale=rationale
                )
                
                session.add(review)
                session.commit()
                logger.info(f"ChangeRequest {request_code} revisada como {decision} por {reviewer}.")
                return True
            except Exception as e:
                logger.error(f"Failed to process review for {request_code}: {e}")
                raise e

    def approve_request(self, request_code: str, reviewer: str, rationale: str = "Aprovado via Control Plane Mobile") -> bool:
        """
        Aprova um request.
        """
        return self._process_review(request_code, reviewer, rationale, "APPROVED")

    def reject_request(self, request_code: str, reviewer: str, rationale: str = "Rejeitado via Control Plane Mobile") -> bool:
        """
        Rejeita e bloqueia a alteração.
        """
        return self._process_review(request_code, reviewer, rationale, "REJECTED")
