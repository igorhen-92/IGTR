# SKILL: ACID Database Operations — CLIMB 2.0

**Papel**: Instruções sobre versionamento de schema (Alembic) e controle de concorrência (FOR UPDATE).  
**Escopo**: Camada `/src/db` e `/migrations` do CLIMB 2.0.  
**Autoridade**: PRD V2.2 / Protocolo de Resiliência Zero Fault.

---

## 1. Alembic — Versionamento de Tabelas (Obrigatório)

### Regra Suprema:
> Nenhuma tabela é criada ou alterada via `metadata.create_all()` em produção. Todo DDL passa pelo Alembic.
> **LEI DO DIALETO:** O dialeto do banco de dados DEVE ser sempre 'postgresql'. É expressamente proibido o uso de 'sqlite'. Se a string 'DATABASE_URL' não for encontrada ou for inválida localmente, a aplicação deve falhar silenciosamente ou lançar RuntimeError, mas NUNCA criar um .db local.

### Inicialização:
```bash
cd "C:\Projetos\Climb 2.0"
alembic init migrations
```

### Configuração do `alembic.ini`:
```ini
[alembic]
script_location = migrations
sqlalchemy.url = %(DATABASE_URL)s
```

### Configuração do `migrations/env.py`:
```python
from src.db.models import Base
target_metadata = Base.metadata
```

### Fluxo de Migração:
```bash
# Gerar nova revisão
alembic revision --autogenerate -m "create_initial_tables"

# Aplicar migração
alembic upgrade head

# Reverter última migração
alembic downgrade -1
```

### Convenções de Naming:
- Revisões: `rev-XXX_descricao_breve` (ex: `rev-001_create_tv_signals`)
- Cada revisão deve ser atómica (uma responsabilidade por migração).
- **PROIBIDO**: Misturar criação de tabela com inserção de dados seed na mesma revisão.

## 2. SQLAlchemy — Session Management

### Dual Engine Architecture:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import settings

# Engine CLIMB (Read/Write)
climb_engine = create_engine(
    settings.DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
    echo=False,
)

# Engine IGTR (Read-Only ABSOLUTO)
igtr_engine = create_engine(
    settings.IGTR_DATABASE_URL,
    pool_size=3,
    max_overflow=5,
    pool_timeout=10,
    pool_recycle=1800,
    echo=False,
    execution_options={
        "postgresql_readonly": True,
        "postgresql_deferrable": True,
    },
)

ClimbSession = sessionmaker(bind=climb_engine)
IGTRSession = sessionmaker(bind=igtr_engine)
```

### Dependency Injection (FastAPI):

```python
from contextlib import contextmanager

def get_climb_db():
    """Sessão R/W para o banco CLIMB."""
    db = ClimbSession()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def get_igtr_db():
    """Sessão R/O para o banco IGTR."""
    db = IGTRSession()
    try:
        yield db
    finally:
        db.close()
```

## 3. FOR UPDATE — Anti-Double-Spending (CRÍTICO)

### Problema:
Dois webhooks simultâneos com o mesmo `tradeId` podem sobrescrever dados do outro se não houver lock pessimista.

### Solução: `with_for_update()`

```python
from sqlalchemy import select
from src.db.models import TradeActive

async def update_trade_with_lock(db, trade_id: str, new_data: dict):
    """
    Trava a linha do trade durante a atualização.
    Previne race conditions em cenários de alta concorrência.
    """
    stmt = (
        select(TradeActive)
        .where(TradeActive.trade_id == trade_id)
        .with_for_update()  # SELECT ... FOR UPDATE
    )
    trade = db.execute(stmt).scalar_one_or_none()

    if trade is None:
        raise TradeNotFoundError(trade_id)

    for key, value in new_data.items():
        setattr(trade, key, value)

    db.commit()
    return trade
```

### Regras de Uso:
| Cenário | Lock? | Justificativa |
|---------|-------|---------------|
| Leitura de sinal para log (tv_signals) | ❌ | Insert only, sem conflito |
| Atualização de trade ativo (trades_active) | ✅ | Múltiplos sinais podem afetar o mesmo trade |
| Registro de execução do utilizador (user_execution_logs) | ✅ | Utilizador pode enviar duplicatas via Telegram |
| Leitura do IGTR | ❌ | Read-Only, nunca escreve |
| Cálculo de métricas (performance_metrics) | ✅ | Evitar recalcular sobre dados parciais |

## 4. Transações — Padrões Obrigatórios

### Unit of Work Pattern:
```python
def process_signal(db, payload: TVSignalPayload):
    """
    Uma transação atómica que:
    1. Insere o sinal bruto
    2. Atualiza ou cria o trade ativo (com lock)
    3. Só faz commit se TUDO deu certo
    """
    try:
        # 1. Log do sinal bruto (idempotente via opId)
        signal = TVSignal(**payload.model_dump())
        db.add(signal)

        # 2. Lock no trade e atualização
        trade = db.execute(
            select(TradeActive)
            .where(TradeActive.trade_id == payload.tradeId)
            .with_for_update()
        ).scalar_one_or_none()

        if trade:
            trade.last_signal_op_id = payload.opId
            trade.status = payload.evento
        else:
            trade = TradeActive(trade_id=payload.tradeId, ...)
            db.add(trade)

        db.commit()
    except IntegrityError:
        db.rollback()
        logger.warning("Sinal duplicado: opId={}", payload.opId)
        raise DuplicateSignalError(payload.opId)
    except Exception:
        db.rollback()
        raise
```

## 5. Índices Obrigatórios

| Tabela | Coluna(s) | Tipo | Justificativa |
|--------|-----------|------|---------------|
| `tv_signals` | `op_id` | UNIQUE | Idempotência criptográfica |
| `tv_signals` | `trade_id` | INDEX | Lookup por trade |
| `tv_signals` | `received_at` | INDEX | Queries temporais |
| `trades_active` | `trade_id` | PK | Identificador único do trade |
| `trades_active` | `ativo, status` | COMPOSITE INDEX | Filtro por ativo e estado |
| `user_execution_logs` | `trade_id` | INDEX | Join com trades |
| `performance_metrics` | `trade_id` | UNIQUE | 1 métrica por trade |
