# SKILL: FastAPI Resilience — CLIMB 2.0

**Papel**: Regras inegociáveis de tratamento de exceções, logging estruturado e validação de payload.  
**Escopo**: Toda a aplicação FastAPI do CLIMB 2.0.  
**Autoridade**: PRD V2.2 / Protocolo de Resiliência Zero Fault.

---

## 1. Tratamento de Exceções Global (Error Boundary)

### Regra Suprema:
> Nenhuma exceção não tratada deve escapar para o cliente. Todo erro deve ser capturado, logado e devolvido em formato estruturado.

### Implementação Obrigatória no `main.py`:

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from loguru import logger

app = FastAPI(title="CLIMB 2.0", version="2.2.0")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Captura TODA exceção não tratada e loga com stack trace completo."""
    logger.exception(
        "Unhandled exception on {method} {url}",
        method=request.method,
        url=str(request.url),
    )
    return JSONResponse(
        status_code=500,
        content={
            "status": "ERROR",
            "detail": "Internal server error. Incident logged.",
        },
    )
```

### Hierarquia de Erros HTTP:

| Código | Significado no CLIMB | Ação |
|--------|---------------------|------|
| `200` | Sinal processado com sucesso | Log INFO |
| `409` | opId duplicado (idempotência) | Log WARNING + retorno imediato |
| `422` | Payload inválido (Pydantic rejeição) | Log WARNING + detalhes de campo |
| `500` | Erro interno inesperado | Log ERROR + stack trace completo |

## 2. Logging Estruturado via Loguru (OBRIGATÓRIO)

### Regras:
1. **`print()` está BANIDO**. Qualquer `print` no codebase é um defeito de engenharia.
2. Todo log deve ser emitido via `loguru.logger`.
3. Em produção, o formato de saída deve ser **JSON serializado** para parsing por ferramentas externas.
4. Cada log deve conter um `correlation_id` para rastrear o fluxo de um sinal específico.

### Configuração de Referência:

```python
import sys
from loguru import logger

# Remover handler padrão
logger.remove()

# Handler para produção (JSON structured)
logger.add(
    sys.stdout,
    format="{message}",
    serialize=True,       # Saída JSON
    level="INFO",
    enqueue=True,         # Thread-safe
    backtrace=True,       # Stack trace completo em erros
    diagnose=False,       # Sem variáveis locais em produção (segurança)
)

# Handler para desenvolvimento (human-readable)
# logger.add(
#     sys.stdout,
#     format="{time:YYYY-MM-DD HH:mm:ss} | {level:<8} | {name}:{function}:{line} | {message}",
#     level="DEBUG",
# )
```

### Padrão de Uso em Rotas:

```python
@router.post("/webhook/tv")
async def receive_tv_signal(payload: TVSignalPayload):
    correlation_id = payload.opId
    logger.bind(correlation_id=correlation_id, ativo=payload.ativo).info(
        "Sinal TV recebido: evento={evento}, acao={acao}",
        evento=payload.evento,
        acao=payload.acao,
    )
    # ... processar
```

## 3. Validação de Payload via Pydantic Strict

### Regras:
1. **Pydantic `model_config = ConfigDict(strict=True)`** é obrigatório nos schemas de ingestão.
2. Nenhum campo `Any` é permitido. Todo campo deve ter tipo explícito.
3. Campos opcionais devem usar `Optional[T]` com valor default `None`.
4. Strings vazias (`""`) vindas do TradingView devem ser normalizadas para `None` via `@field_validator`.
5. O campo `opId` é a PK de idempotência — deve ser `str` não-vazio e não-nulo.

### Validadores Obrigatórios:

```python
from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional

class TVSignalPayload(BaseModel):
    model_config = ConfigDict(strict=True)

    opId: str  # PK de idempotência — NUNCA nulo

    @field_validator("opId")
    @classmethod
    def opid_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("opId é obrigatório e não pode ser vazio")
        return v.strip()
```

## 4. Timeouts e Circuit Breakers

| Componente | Timeout | Ação se exceder |
|------------|---------|-----------------|
| Webhook TV (request body) | 5s | 408 Request Timeout |
| Query ao Climb DB | 15s | 500 + log ERROR |
| Query ao IGTR DB | 10s | 500 + log ERROR + fallback graceful |
| Chamada Telegram API | 10s | Log WARNING + retry 1x |

## 5. Middleware de Segurança

```python
from fastapi import Header, HTTPException

async def verify_webhook_secret(x_webhook_secret: str = Header(...)):
    """Valida que o webhook veio do TradingView (ou fonte autorizada)."""
    if x_webhook_secret != settings.WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized")
```

Aplicar via `Depends()` em todas as rotas de webhook.
