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
    def __init__(self, asset: str, side: str, qty: int, price: float, stop: float, target: float):
        self.asset = asset
        self.side = side.upper() # BUY or SELL
        self.qty = qty
        self.price = price
        self.stop = stop
        self.target = target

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
        logger.info(f"Received Order Intent: {intent.side} {intent.qty} {intent.asset} @ {intent.price}")
        
        if self.mode == ExecutionMode.SHADOW:
            logger.info("-> [SHADOW] Registered in local Database only. No broker logic triggered.")
            return "shadow_receipt_0001"
            
        elif self.mode == ExecutionMode.ADVISORY:
            logger.info("-> [ADVISORY] Bypassing broker submit. Delivery tier will notify human.")
            return "advisory_notify_0001"
            
        elif self.mode == ExecutionMode.SEMI_AUTO:
            logger.info("-> [SEMI_AUTO] Submitting to PaperTrading Route...")
            return self._mock_submit_to_broker(intent)
            
        elif self.mode == ExecutionMode.FULL_AUTO:
            logger.warning("-> [FULL_AUTO] EXECUTING REAL FINANCIAL INSTRUMENT")
            return self._real_submit_to_broker(intent)
            
        return None

    def _mock_submit_to_broker(self, intent: OrderIntent) -> str:
        # Stub logic para API de Papertrading
        return f"paper_route_{intent.asset}_001"

    def _real_submit_to_broker(self, intent: OrderIntent) -> str:
        # Lógica restrita (Apenas ativada com chave mestre em prod na nuvem)
        raise NotImplementedError("Real submits requires Master Hardware Key in Blueprint 3.0.")
