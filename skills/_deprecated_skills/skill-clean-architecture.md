# SKILL: Clean Architecture — CLIMB 2.0

**Papel**: Define a topologia de pastas obrigatória e as regras de dependência entre camadas.  
**Escopo**: Repositório `C:\Projetos\Climb 2.0` (Render deployment).  
**Autoridade**: PRD V2.2 / Blueprint Arquitetural V2.0.

---

## 1. Topologia de Diretórios Obrigatória

```
/climb_2.0_core (raiz do repositório)
├── render.yaml                     # IaC: Definição de serviços Render
├── requirements.txt                # Dependências Python (pinadas)
├── alembic.ini                     # Configuração Alembic
├── task_principal.txt              # SSOT de estado do projeto
├── PRD e Blueprint.txt             # Constituição do projeto
│
├── /src                            # Código-fonte da aplicação
│   ├── __init__.py
│   ├── main.py                     # Entrypoint FastAPI (lifespan, middleware, error handlers)
│   ├── config.py                   # Settings via pydantic-settings (env vars)
│   │
│   ├── /api                        # Camada de Interface (Webhooks e Rotas)
│   │   ├── __init__.py
│   │   ├── tv_webhook.py           # POST /webhook/tv — ingestão TradingView
│   │   └── telegram_webhook.py     # POST /webhook/telegram — respostas do utilizador
│   │
│   ├── /schemas                    # Contratos de Dados (Pydantic Models)
│   │   ├── __init__.py
│   │   ├── tv_payload.py           # 38 campos vNext do ExecManagerPro
│   │   └── user_response.py        # Schema de resposta manual do utilizador
│   │
│   ├── /core                       # Lógica de Negócio (Camada Pura)
│   │   ├── __init__.py
│   │   ├── state_machine.py        # Máquina de 8 estados do trade lifecycle
│   │   ├── trade_processor.py      # Orquestrador: sinal → estado → ação
│   │   └── idempotency.py          # Verificação de opId duplicado
│   │
│   ├── /db                         # Camada de Persistência
│   │   ├── __init__.py
│   │   ├── session.py              # Engine + Session Factory (R/W Climb, R/O IGTR)
│   │   └── models.py               # ORM SQLAlchemy (tv_signals, trades_active, etc.)
│   │
│   ├── /services                   # Serviços Externos (Side Effects)
│   │   ├── __init__.py
│   │   ├── telegram_bot.py         # Envio/recepção de mensagens Telegram
│   │   └── notification_manager.py # Gestor unificado de alertas
│   │
│   └── /analytics                  # Motor de Ciência de Dados
│       ├── __init__.py
│       ├── igtr_bridge.py          # Conexão READ-ONLY ao banco IGTR
│       ├── kpi_engine.py           # Motor de +50 KPIs
│       └── regime_analyzer.py      # Segmentação por regime de mercado
│
├── /migrations                     # Alembic: Histórico de migração SQL
│   └── versions/
│
└── /tests                          # Testes automatizados
    ├── __init__.py
    ├── test_payload_validation.py
    └── test_idempotency.py
```

## 2. Regras de Dependência entre Camadas (LEI SUPREMA)

A direção de dependência é UNIDIRECIONAL e DESCENDENTE:

```
API → Core → DB
API → Schemas (validação de entrada)
Core → Schemas (tipos de domínio)
Core → DB (persistência via session)
Services → Core (efeitos colaterais após lógica)
Analytics → DB (leitura de dados)
```

### Proibições Absolutas:
| Regra | Descrição |
|-------|-----------|
| **P1** | Rotas (`/api`) NUNCA importam `models.py` ou `session.py` diretamente. Toda persistência passa pela camada `/core`. |
| **P2** | A camada `/core` NUNCA importa FastAPI (`Request`, `Response`, `HTTPException`). Ela é framework-agnostic. |
| **P3** | A camada `/db` NUNCA contém lógica de negócio. Apenas definição de tabelas e gerenciamento de sessão. |
| **P4** | A camada `/schemas` NUNCA importa SQLAlchemy. Pydantic e ORM são mundos separados. |
| **P5** | A camada `/analytics` pode ler de ambos os bancos (Climb R/W, IGTR R/O) mas NUNCA escreve no IGTR. |

## 3. Convenções de Código

- **Nomenclatura de Arquivos**: `snake_case.py`, sempre descritivo.
- **Imports**: Absolutos a partir de `src.` (ex: `from src.schemas.tv_payload import TVSignalPayload`).
- **Type Hints**: Obrigatórios em toda função pública.
- **Docstrings**: Google-style em toda classe e função pública.
- **Logging**: Exclusivamente via `loguru.logger`. Print statements estão BANIDOS.

## 4. Protocolo de Novos Módulos

Antes de criar qualquer novo arquivo `.py`:
1. Verificar se a camada correta foi escolhida (API? Core? Service?).
2. Verificar se não viola as Proibições P1-P5.
3. Criar o `__init__.py` correspondente se não existir.
4. Registrar a adição no `task_principal.txt`.
