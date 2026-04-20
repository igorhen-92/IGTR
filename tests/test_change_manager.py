import os
from dotenv import load_dotenv
import logging

from src.core.change_manager import ChangeManager
from src.core.database_manager import SovereignDatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TestChangeManager")

def run_test():
    load_dotenv()
    db = SovereignDatabaseManager()
    
    logger.info("Instanciando ChangeManager...")
    manager = ChangeManager()
    
    # 1. Submeter Request
    payload = {
        "setup_id": "W4.INST",
        "risk_budget_brl": 15000,
        "max_exposure": 0.15
    }
    
    req_code = manager.submit_change_request(
        requester="igorh@igtr.com",
        target_scope="RISK_BUDGET",
        env="PROD",
        payload=payload
    )
    
    logger.info(f"Request submetido: {req_code}")
    
    # Valida no DB
    with db.get_session() as session:
        from src.models.governance import ChangeRequest
        cr = session.query(ChangeRequest).filter_by(request_code=req_code).first()
        assert cr is not None, "ChangeRequest não persistido."
        assert cr.status == "PENDING", "Status incorreto."
        logger.info("[DB CHECK] ChangeRequest verificado. Status: PENDING")
        
    # 2. Aprovar Request
    manager.approve_request(
        request_code=req_code,
        reviewer="risk_executive@igtr.com",
        rationale="Orçamento 15k aprovado via Comitê de Alocação."
    )
    
    # Valida no DB
    with db.get_session() as session:
        from src.models.governance import ChangeRequest, ChangeRequestReview
        cr_final = session.query(ChangeRequest).filter_by(request_code=req_code).first()
        assert cr_final.status == "APPROVED", "Status da ChangeRequest não foi atualizado."
        
        review = session.query(ChangeRequestReview).filter_by(change_request_id=cr_final.id).first()
        assert review is not None, "ChangeRequestReview não persistido."
        assert review.decision == "APPROVED", "Decisão incorreta no Review."
        
        logger.info("[DB CHECK] ChangeRequest atualizado (APPROVED) e Review persistido.")
        logger.info(f"-> Razão da Aprovação: {review.rationale}")
        
    logger.info(">> TESTE END-TO-END DO CONTROL PLANE CONCLUÍDO COM SUCESSO <<")

if __name__ == "__main__":
    run_test()
