"""
IGTR Blueprint 3.0 - Broker Abstraction Layer
Gerencia os Níveis de Execução (Shadow, Advisory, Full Auto) e mapeia
intenções do core quantitativo para chamadas de corretora/mock_accounts.
"""
import enum
import logging
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BrokerAdapter")

class ExecutionMode(enum.Enum):
    SHADOW = "SHADOW"          # Executa trade internamente no banco (tracking) D+1. Não despacha boleta real.
    ADVISORY = "ADVISORY"      # Despacha apenas alerta de montagem via Telegram/Make, não manda boleta para o Broker.
    SEMI_AUTO = "SEMI_AUTO"    # Envia boleta para mock/papertrading oficial da corretora para validação externa.
    FULL_AUTO = "FULL_AUTO"    # Acesso direto e real financeiro [DANGER ZONE].

class OrderIntent:
    def __init__(self, asset: str, side: str, qty: int, price: float, stop: float, target: float, decision_id: str = "UNK_DECISION"):
        self.asset = asset
        self.side = side.upper() # BUY or SELL
        self.qty = qty
        self.price = price
        self.stop = stop
        self.target = target
        self.decision_id = decision_id

class BrokerAdapter:
    """
    Adapter que centraliza a comunicação do motor com o mundo real.
    Garante isolamento: O motor quant gera a OrderIntent, o BrokerAdapter a despacha.
    """
    
    def __init__(self, mode: ExecutionMode = ExecutionMode.SHADOW):
        self.mode = mode
        logger.info(f"BrokerAdapter initialized in mode: {self.mode.name}")
        
    def submit_order(self, intent: OrderIntent) -> Optional[str]:
        """
        Recebe a intenção primária e resolve o que fazer baseado no Mode.
        """
        logger.info(f"Received Order Intent: {intent.side} {intent.qty} {intent.asset} @ {intent.price} [Decision: {intent.decision_id}]")
        
        # [PASSO 3] SEGURANÇA E IDEMPOTÊNCIA DO BROKER ADAPTER
        from src.core.database_manager import SovereignDatabaseManager
        from src.models.ops import OrderIntent as OrderIntentModel
        db = SovereignDatabaseManager()
        
        with db.get_session() as session:
            existing = session.query(OrderIntentModel).filter(
                OrderIntentModel.decision_id == intent.decision_id,
                OrderIntentModel.asset == intent.asset,
                OrderIntentModel.side == intent.side
            ).first()
            
            if existing:
                logger.warning(f"Duplicate Intent Blocked: Intent for {intent.asset} ({intent.side}) under {intent.decision_id} already exists.")
                return existing.adapter_receipt
        
        receipt = None
        
        if self.mode == ExecutionMode.SHADOW:
            logger.info("-> [SHADOW] Registered in local Database only. No broker logic triggered.")
            receipt = "shadow_receipt_0001"
            
        elif self.mode == ExecutionMode.ADVISORY:
            logger.info("-> [ADVISORY] Bypassing broker submit. Delivery tier will notify human.")
            receipt = "advisory_notify_0001"
            
        elif self.mode == ExecutionMode.SEMI_AUTO:
            logger.info("-> [SEMI_AUTO] Submitting to PaperTrading Route...")
            receipt = self._mock_submit_to_broker(intent)
            
        elif self.mode == ExecutionMode.FULL_AUTO:
            logger.warning("-> [FULL_AUTO] EXECUTING REAL FINANCIAL INSTRUMENT")
            receipt = self._real_submit_to_broker(intent)
            
        else:
            return None
            
        with db.get_session() as session:
            try:
                db_intent = OrderIntentModel(
                    decision_id=intent.decision_id,
                    asset=intent.asset,
                    side=intent.side,
                    quantity=intent.qty,
                    price=intent.price,
                    stop_price=intent.stop,
                    target_price=intent.target,
                    execution_mode=self.mode.name,
                    adapter_receipt=receipt,
                    status="SUBMITTED"
                )
                session.add(db_intent)
                session.commit()
                logger.info(f"Intent {intent.asset} materializado em ops.order_intents sob modo {self.mode.name}")
            except Exception as e:
                logger.error(f"[FATAL] Falha gravando intenção soberana: {e}")
                
        return receipt

    def _mock_submit_to_broker(self, intent: OrderIntent) -> str:
        # Stub logic para API de Papertrading
        return f"paper_route_{intent.asset}_001"

    def _real_submit_to_broker(self, intent: OrderIntent) -> str:
        # Lógica restrita (Apenas ativada com chave mestre em prod na nuvem)
        raise NotImplementedError("Real submits requires Master Hardware Key in Blueprint 3.0.")
