import logging
import random
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class BaseBrokerAdapter(ABC):
    """Interface abstrata para qualquer broker/executor."""
    
    @abstractmethod
    def submit_order(self, order_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Submete uma ordem e retorna o resultado do broker."""
        pass
    
    @abstractmethod
    def get_adapter_name(self) -> str:
        pass

class PaperTradingAdapter(BaseBrokerAdapter):
    """
    Adapter de Paper Trading: simula execução sem capital real.
    Configurável com slippage e latência artificial.
    """
    
    DEFAULT_SLIPPAGE_BPS = 5.0   # 5 basis points de slippage padrão
    DEFAULT_LATENCY_MS = 50.0    # 50ms de latência simulada
    
    def get_adapter_name(self) -> str:
        return "PAPER"
    
    def submit_order(self, order_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Simula um fill instantâneo com slippage configurável."""
        intended_price = order_payload.get("intended_price", 100.0)
        direction = order_payload.get("direction", "BUY")
        quantity = order_payload.get("quantity", 100)
        
        # Simula slippage (adverso à direção)
        slippage_pct = self.DEFAULT_SLIPPAGE_BPS / 10000.0
        if direction == "BUY":
            fill_price = intended_price * (1 + slippage_pct)
        else:
            fill_price = intended_price * (1 - slippage_pct)
        
        # Latência artificial com jitter
        latency = self.DEFAULT_LATENCY_MS + random.uniform(-10, 30)
        
        return {
            "status": "FILLED",
            "fill_price": round(fill_price, 4),
            "fill_quantity": quantity,
            "slippage_bps": round((fill_price - intended_price) / intended_price * 10000, 2),
            "latency_ms": round(latency, 1),
            "broker_fill_id": f"PAPER-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
            "broker_timestamp": datetime.now(timezone.utc)
        }

class TradingViewWebhookAdapter(BaseBrokerAdapter):
    """
    Adapter que recebe sinais do TradingView via Webhook.
    NÃO executa diretamente — apenas traduz o payload do TV para o formato interno.
    A execução real é delegada a outro adapter (DMA, OMS, etc).
    """
    
    def get_adapter_name(self) -> str:
        return "TRADINGVIEW"
    
    def submit_order(self, order_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        No modo TradingView, a ordem é RECEBIDA (não enviada).
        Este adapter registra o sinal traduzido. O fill real vem de outro canal.
        """
        return {
            "status": "SIGNAL_RECEIVED",
            "fill_price": None,
            "fill_quantity": None,
            "slippage_bps": None,
            "latency_ms": None,
            "broker_fill_id": None,
            "broker_timestamp": datetime.now(timezone.utc)
        }

class BrokerFactory:
    """Factory para instanciar o adapter correto."""
    
    _adapters = {
        "PAPER": PaperTradingAdapter,
        "TRADINGVIEW": TradingViewWebhookAdapter,
    }
    
    @classmethod
    def get_adapter(cls, adapter_name: str) -> BaseBrokerAdapter:
        adapter_cls = cls._adapters.get(adapter_name.upper())
        if not adapter_cls:
            raise ValueError(f"Adapter '{adapter_name}' não registrado. Disponíveis: {list(cls._adapters.keys())}")
        return adapter_cls()
