from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class TelegramWebhookPayload(BaseModel):
    command: str = Field(..., description="Comando executado via Make.com (ex: APPROVE_SETUP, REJECT_SETUP, PANIC_KILL)")
    setup_id: Optional[str] = Field(None, description="ID do Setup alvo, se aplicável")
    author: str = Field("Institutional Board", description="Quem disparou o comando (ex: Make.com, Trading Council)")
    reason: Optional[str] = Field(None, description="Motivo ou justificativa para veto/aprovação")
    metrics_snapshot: Optional[Dict[str, Any]] = Field(None, description="Snapshot de métricas enviado no momento do comando")
    security_token: str = Field(..., description="Token cego validado pelo gateway para garantir autenticidade da requisição")

class TelegramWebhookResponse(BaseModel):
    status: str
    message: str
    executed_command: str
    timestamp: str
