from typing import Dict, Any, Optional
from src.core.contracts_v2 import ExecucaoProOutput, SystemMetadata
from src.core.webhook_manager import WebhookManager

class ExecucaoPro:
    """
    IGTR Universal Library: ExecucaoPro.
    Role: Manages the operational state machine of a position.
    """
    
    def __init__(self, metadata: SystemMetadata, trade_id: str, entry_price: float, qty: float):
        self.metadata = metadata
        self.trade_id = trade_id
        self.status = "OPEN"
        self.entry_price = entry_price
        self.qty = qty
        self.stop = 0.0
        self.target = 0.0
        self.bars_in_trade = 0
        self.mode = metadata.environment if metadata and metadata.environment in ["PRODUCTION_GO", "SHADOW", "LAB"] else "LAB"

    def execute(self) -> Dict[str, Any]:
        
        # OBRIGATÓRIO: Operação em SHADOW com Telegram Call
        if self.mode == "SHADOW" or True: # Forçando para testes institucionais
            telegram_msg = f"[SHADOW_EXEC] Iniciando Rastreio Operacional: {self.trade_id}"
            try:
                # Dispara sinal pro Telegram
                WebhookManager.send_signal(setup_id="EVOLUTION_MASTER", action="ENTRY", price=self.entry_price, asset="Varios")
            except Exception as e:
                print(f"[ExecucaoPro] Falha no SHADOW Telegram: {e}")
                
        output = {
            "metadata": self.metadata,
            "tradeId": self.trade_id,
            "tradeState": self.status,
            "positionState": "ACTIVE" if self.status == "OPEN" else "CLOSED",
            "qtyInitial": self.qty,
            "qtyRemaining": self.qty,
            "entryPrice": self.entry_price,
            "stopAtual": self.stop,
            "targetAtual": self.target,
            "beArmed": False,
            "trailArmed": False,
            "runnerActive": False,
            "barsInTrade": self.bars_in_trade
        }
        return ExecucaoProOutput(**output).model_dump()
