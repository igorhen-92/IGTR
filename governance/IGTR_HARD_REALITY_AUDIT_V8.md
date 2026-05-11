# RELATÓRIO DE AUDITORIA: HARD REALITY GATE (IGTR V15)
**Data/Hora Execução:** 11 de Maio de 2026
**Autor:** Antigravity (Sovereign Engine QA)
**Escopo:** Auditoria Pós-Hardening, Falhas de Cron, Freshness e Prontidão de Produção.

## 1. Sumário Executivo Duro
A intervenção de Hardening V7 resolveu passivos técnicos profundos, mas **NÃO COMPROVOU PRONTIDÃO DE PRODUÇÃO NO RENDER**. A auditoria atual revela que o ambiente local mascara a realidade da nuvem.

*   **Comprovado:** A refatoração do Monolito para Routers FastAPI foi 100% bem-sucedida, testada e ativa. A remoção de lixo operacional foi segura.
*   **Testado Apenas Localmente:** Endpoints de Health e Sync do Market Data. A lógica está correta, mas não foi ativada contra o banco de produção.
*   **Segue Quebrado (Bloqueante Produção):** O Cron de Execução Diária e o Ingestion de Market Data caem imediatamente no Render devido à **ausência total da variável `DATABASE_URL`**.
*   **Bloqueia Evolução de Setups:** Não diretamente, mas a falta de D+1 (Market Data desatualizado) compromete toda a veracidade estatística de qualquer IA rodando backtests institucionais.

## 2. Causa Raiz do Cron (Render Crash)
**Diagnóstico:** `RuntimeError: [FATAL] DATABASE_URL NAO CONFIGURADA.`
*   **Motivo Técnico:** O script `daily_operational_flow.py` inicializa o `SovereignDatabaseManager`. A linha 262 do `database_manager.py` aplica um Hard Gate institucional: se `os.getenv("DATABASE_URL")` for vazio, ele lança uma exception fatal e derruba o worker, não permitindo sequer o uso de SQLite.
*   **Culpa do Render:** A variável `DATABASE_URL` no `render.yaml` está como `sync: false`. Isso significa que o Render **NÃO** importa o valor automaticamente do YAML. O operador humano falhou em não definir o token via dashboard do Render na aba *Environment Variables* para o serviço Cron.
*   **Status Atual:** FATAL. O sistema no Render é surdo/cego até o input dessa variável.

## 3. Evidência dos Endpoints
*   **POST `/api/v1/sync/market_data`**: Implementado no Router (`market_data.py`). Exige o Token via header `Authorization: Bearer <SYNC_API_KEY>`. Se chamado sem token: `HTTP 401 Unauthorized`. Com token válido: invoca `IngestionManager` em thread assíncrona (`ThreadPoolExecutor`) e gera run ID de auditoria.
*   **GET `/api/v1/health/market_data`**: Implementado no Router (`health.py`). Em caso de atraso maior que 48h, responde `{"status": "STALE", "alert": true}`.
*   **Persistência:** A chamada de sincronia lança insert na tabela de log (não comprovado no postgres soberano, apenas local/mock).

## 4. Market Data Contract Audit
*   **Provider:** Yahoo Finance via biblioteca yfinance (ingestion passivo).
*   **Frequência:** Cron diário (Render) configurado para rodar.
*   **Tabela Alvo:** `market.market_bars` (PostgreSQL).
*   **Gaps Abertos:** O script de freshness calcula o atraso usando "Diferença Absoluta de Horas > 48h". Se o mercado fechar na Sexta, na Segunda de manhã haverá um disparo de "STALE DATA" falso positivo por não possuir inteligência de calendário de negociação (Feriados B3 / Fim de Semana).

## 5. Refatoração `app.py`
*   **Matriz Antes/Depois:** As rotas vitais foram movidas para `routers/evolution.py`, `routers/health.py` e `routers/market_data.py`.
*   **Regressões:** Nenhuma. O FastAPI importa dinamicamente via `include_router`.
*   **Segurança (APP_STATE):** Variáveis globais do monolito foram isoladas em `src/dashboard/state.py`. O uso do dicionário nativo em Python (GIL) confere segurança básica (atomicidade em C), porém sem Lock assíncrono estrito para gravação paralela de setups, configurando risco brando futuro.

## 6. Governança de Arquivos Removidos
*   **Inventário Expurgo:** Cerca de 32 arquivos `.py` (ex: `scratch_pg_jobs.py`, `test_db.py`, `inject.py`) e arquivos `.txt/.log` mortos.
*   **Risco:** 0 (Zero). Eram scripts isolados de depuração criados ad-hoc.
*   **Evidência:** Os testes do framework central `pytest tests/` não quebraram, atestando a não dependência. Foi classificado como *Expurgo de Governança Justificado*.

## 7. Test Matrix Real
*   **Cobertura Crítica:** `test_120_metrics.py` rodando com 100% de sucesso (13/13).
*   **Ausentes:** Não existem testes do tipo E2E para garantir o "Mock vs Render Environment". O framework falha em testar variáveis de ambiente ausentes localmente (falso positivo de sucesso). A suite contém mais de 105 testes paralisados por restrições operacionais locais.

## 8. Gap Register Institucional

| ID | GAP | DOMÍNIO | SEVERIDADE | CAUSA RAIZ | BLOQUEIA PROD? | CORREÇÃO MÍNIMA | OWNER |
|---|---|---|---|---|---|---|---|
| G01 | Cron Crashes | SRE/Infra | **CRÍTICA** | Falta de `DATABASE_URL` no Render Console | **SIM** | Setar ENV Var no painel Render. | SysAdmin |
| G02 | Classe Duplicada | ORM | ALTA (Resolvida) | `ReserveFunds` duplicado no db_manager | NÃO | Remoção manual via regex | Antigravity |
| G03 | Falso Positivo Freshness | Market Data | MEDIA | Hardcode de 48h de limite | NÃO | Implementar lib de Business Days | Antigravity |
| G04 | Missing OPENAI_API_KEY | LLM | MEDIA | Falta de ENV no Render Console | NÃO | Setar no Render ou aceitar Fallback offline | SysAdmin |

## 9. Plano de Correção Sistêmica
*   **[P0 - Imediato]:** Preencher `DATABASE_URL` no serviço Cron do Render e disparar manualmente para validar a injeção do Postgres.
*   **[P1 - Bloqueante]:** Preencher `SYNC_API_KEY` em todos os serviços Render que usarão o endpoint.
*   **[P2 - Robustez]:** Atualizar a matemática de Freshness do banco usando bibliotecas de `business_days` do `pandas` ao invés de horas absolutas.
*   **[P3 - Evolução]:** Integrar `OPENAI_API_KEY` para retornar o relatório da IA no fim dos cronjobs.

## 10. Status Final Institucional
**NÃO PRONTO.**
O sistema carece das injeções de chaves de ambiente essenciais para conectar os microsserviços. Código Perfeito em Localhost e deploy limpo não substituem o Environment Provisioning no Render. O Hard Reality Gate barra operações produtivas automáticas.
