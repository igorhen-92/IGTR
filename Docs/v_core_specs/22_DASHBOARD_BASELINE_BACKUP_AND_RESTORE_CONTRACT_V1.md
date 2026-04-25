# DASHBOARD BASELINE BACKUP AND RESTORE CONTRACT V1

**Objetivo:** Garantir a total reversibilidade do front-end e do esquema de API consumível (Cockpit), congelando a baseline atual produtiva e testando os ritos de fallback para coibir desastres irrecuperáveis ao alterar os complexos Charts e Dashboards de V7 JS.

## 1. Regra de Ouro (A Baseline Restaurável)
- O Dashboard Atual V7, mesmo incompleto, **É TRATADO COMO BACKUP DE SOBERANIA (BASELINE CONGELADA)**.
- Nenhuma aba ("Setup Viewer", "Labs") nova vai para Produção na UI sem que exista um mecanismo visual ou script puro testado que recoloque os HTMLs/JS na estaca Baseline Instante-Zero de 10 Segundos atrás.

## 2. Estratégia de Versionamento
A. **Estratégia de Versionamento Front (`app_v7.html` e `app_v7.js`)**
- Geração compulsória de `app_v7_baseline_{HASH}.html`.

B. **Estratégia de Versionamento Backend (Endpoints API)**
- FastAPI deve conter Prefixos de Router Clássicos (`/api/v7/base/` vs `/api/v7/canary/`). Em desastres táticos do Router Beta, o Rollback retorcecionará os fetch requests JS para o V7_Base.

C. **Estratégia de Versionamento de Queries SQL**
- Migrations (`alembic` ou `database_patch.py`) NUNCA droparam views legadas. Toda nova Query (ex: 120 métricas) deve nascer dentro de uma View Secundária (`vw_metrics_120_v1`). A Baseline permanece atacando a tabela crua.

## 3. O Changlog por Fase de Correção
| Data | Ticker do Commit / Snapshot Oficial | Versão Estável | Versão Draft/Alvo | Causa e Modificação | Prova Restore |
| --- | --- | --- | --- | --- | --- |
| ATUAL | Baseline de Criação do Contrato | `CockpitV7-B1` | `CockpitV7-B1` | Congelamento Oficial do Core Dashboard. | NÃO_TEVE_FALHA |

## 4. Plano de Rollback 
Se o Cockpit explodir no Render:
1. Ativação via interface (se existente) local clicando em **[Restore Baseline]** na Root do Projeto.
2. Script autônomo executa um `git reflog`/hard reset (nível HFC DEV) ou re-link físico dos arquivos HTML em `src/dashboard/templates/` para apontar ao Snapshot original.
3. Reload do Gunicorn/Uvicorn em - 500ms.
4. Confirmação Visual pelo Owner.

## 5. Como Isso Aparece no Cockpit?
No cabeçalho ou Footer executivo, deverá existir o `Readiness Card Dashboard`: 
- `Current Baseline ID`
- `[ROLLBACK ENGINE: ACTIVE]`
- `[FALLBACK SERVER: STANDBY]`
