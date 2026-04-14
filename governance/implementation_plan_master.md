# IGTR — IMPLEMENTATION PLAN MESTRE (Wave 1.6+)

Este é o documento-mãe de design, arquitetura e implementação do IGTR. Nenhuma mudança de sistema deve ser executada sem estar formalmente registrada neste arquivo.

## 🌉 Visão Geral
O IGTR é um sistema multicamada de decisão operando sob o **IGTR MASTER BLUEPRINT FINAL (v5)**. 
A arquitetura é baseada em **Contratos Formais (Pydantic)**, **Imutabilidade de Componentes** e **Governança Institucional**.

---

## 🏛️ Arquitetura Técnica (v1.6)

### Camada de Contratos (`src/core/contracts.py`)
- **ContextPack**: Metadados de mercado e regime.
- **SignalPack**: 19 gatilhos universais da biblioteca EntradaPro.
- **QualityPack**: Métrica unificada de assertividade e fragilidade.
- **RobustnessPack**: Resultados de Monte Carlo e testes de estresse.
- **DecisionPack**: Recomendação final de operação (ALLOW/REJECT).

### Classificação de Imutabilidade
- **LOCKED**: `sinais_pro.py`, `qualidade_pro.py`, `robustez_pro.py`. (v1.5+)
- **STABLE**: `avaliacao_pro.py`, `contexto_pro.py`. (v1.5+)
- **EXPERIMENTAL**: `dashboard_pro.py`, `telegram_pro.py`.

---

## 🏗️ Blocos de Implementação (Wave 1.6 - Consolidação)

### Block A — Saneamento e Organização
- **Arquitetura Documental**: Criação dos Três Artefatos Mestres em `/governance/`.
- **Archive**: Movimentação de todos os walkthroughs e tasks antigos para `/governance/archive/`.
- **Evidence Layer**: Padronização do diretório `/evidence/` para relatórios operacionais persistentes.

### Block B — Auditoria Geral do Projeto
- **Blueprint Alignment**: Auditoria dos 13 domínios críticos contra o Blueprint v5.
- **ADR Audit**: Registro formal das decisões tomadas desde a Wave 1.1 até a Wave 1.5.
- **Library Review (10 Rodadas)**: Revisão detalhada de acoplamento, contratos e risco de regressão.

### Block C — Funcionalidades e Deploy
- **Telegram & Make**: Verificação e formalização da integração via webhooks.
- **Render Deployment**: Criação do plano formal para migrar o IGTR para o Render.
- **Dashboard Recovery**: Auditoria e limpeza de Shadow Data no front-end.

---

## 🏛️ Governança de Mudanças (v1.6+)

1. **Change Request (CR)**: Toda mudança em componentes `LOCKED` ou `STABLE` exige um CR formal em `Docs/governance/cr_template.md`.
2. **Institutional Gate**: Nenhuma promoção para produção ocorre sem a passagem bem-sucedida pelo `institutional_e2e_gate.py`.
3. **Versão GitHub**: Toda versão estável deve possuir uma Tag/Release coerente no GitHub.
4. **Nada Muda fora do Plan Mestre**: O Plano Mestre é a única fonte de verdade.

---

## 🏛️ Plano de Verificação

### Automated Tests
- `institutional_e2e_gate.py` (Rule 15).
- `mass_audit_v17.py` (Library audit).
- `verify_integrity.py` (File integrity check).

### Manual Verification
- Revisão da Diretoria (13 visões).
- Revisão do Conselho (4 visões).

---

## 🏗️ Wave 1.7 — Validação Operacional Real (2026-04-02)

### Objetivo
Comprovar que o IGTR processa dados reais de mercado com base HDF5 íntegra e sincronismo D-1.

### Execução
- Script `audit_market_data_v17.py`: auditoria de 80 ativos na base HDF5.
- `data_sync_institutional.py`: ingestão com `end_date = datetime.now()` (fix do hardcode).
- `institutional_e2e_gate.py`: reescrito para ler HDF5 real (não sample JSON).

### Evidências
- `evidence/asset_integrity_report_v1.7.csv` — 80 ativos, range 2Y, D-1 = 2026-04-01 16:00.

---

## 🏗️ Wave 1.8 — Correção do Dashboard (2026-04-02)

### Causa Raiz (3 problemas em cascata)

| # | Problema | Local | Tipo |
|---|---|---|---|
| 1 | `from src.core.tick_ingestion_manager import TickIngestionManager` | `app.py:11` | Módulo inexistente → crash imediato |
| 2 | `SovereignSetupList` usada em `app.py` mas não definida em `contracts.py` | `contracts.py` | Classe faltando |
| 3 | Emojis incompatíveis com charset cp1252 (Windows) | `.bat` / uvicorn | UnicodeEncodeError → saída silenciosa |

### Solução Aplicada

| Arquivo | Ação |
|---|---|
| `src/dashboard/app.py` | Remoção do import morto `TickIngestionManager` |
| `src/core/contracts.py` | Adição de `class SovereignSetupList(BaseModel)` |
| `start_igtr_sovereign.bat` | Reescrita com `PYTHONIOENCODING=utf-8`, `PYTHONUTF8=1`, `chcp 65001`, uvicorn direto |

### Resultado Comprovado
- `Application startup complete.` — confirmado.
- `http://127.0.0.1:8000` — **HTTP 200 OK**.
- `70 setups carregados` — confirmado via `/api/v14/setups`.

### Evidências Físicas
- `evidence/log_dashboard_start.txt`
- `evidence/dashboard_response.txt`
- `evidence/env_check.txt`

---

## 🏗️ Wave 1.9 — Relatórios Institucionais e Carteira Real (2026-04-02)

### Objetivo
Automatizar a geração de inteligência operacional diária, transformando setups abstratos em planos de execução concretos para swing trade.

### Design de Seleção (Composite Score)
A seleção não é baseada apenas em lucro, mas em um score ponderado:
- **Profit Factor (20%)**
- **Winrate (15%)**
- **Robustness Score (20%)**
- **Temporal Stability (15%)**
- **Sharpe Ratio (10%)**
- **Recovery Factor (10%)**
- **Statistical Weight (10%)** (Penaliza setups com menos de 100 trades)

### Gestão de Carteira (R$ 15.000)
- **Alocação**: Equalizada (R$ 1.875 por posição) para garantir diversificação em 8 ativos.
- **Risco**: Limitado a 2% do capital por trade.
- **Exposure**: Alavancagem máxima de 1.5x permitida via setups curtos/longos concomitantes.

### Integração Telegram/Make
- Geração de payload formatado para webhook.
- Campos: Top Trades, Risco Total, Exposição, Expectativa.

### Evidências
- `evidence/daily_reports/YYYY-MM-DD.json`
- `evidence/daily_validation/YYYY-MM-DD.json`
- `evidence/daily_reports/YYYY-MM-DD_telegram_payload.txt`

---

---

## 🏗️ Wave 2.0 — Saneamento de Governança e Correção Telegram (CONCLUÍDO)

### Objetivo
Resolver a falha de entrega no Telegram (Bug 401), alinhar a arquitetura ao padrão Bot API (ADR 0010) e sincronizar 100% da governança.

### Saneamento e Arquitetura
- **ADR 0010**: Implementação da arquitetura IGTR -> Make -> Telegram Bot API (Proibido Web/Browser).
- **Task Master Sync**: 100% dos blocos reconciliados com evidências físicas.
- **Dual Review Artifacts**: Pareceres `internal_council_review_w2.md` e `external_sovereign_review_w2.md` aprovados com veredito CONCLUÍDO.

### Auditoria Técnica
- **Isolation Testing**: Validação com sucesso (Status 200) via `src/scripts/test_webhook_isolation.py`.
- **Daily Report Delivery**: Relatório real enviado e recebido com sucesso no canal final.
- **Blueprint Audit**: Auditoria de aderência absoluta aos 13 domínios críticos.
- **10-Round Audit**: Revisão exaustiva das bibliotecas core concluída.

### Evidências Geradas
- `governance/evidence_mapping.md`
- `governance/internal_council_review_w2.md`
- `governance/external_sovereign_review_w2.md`
- `governance/render_mcp_transition_plans.md`
- `evidence/library_audit_full_10_rounds.md`
- `docs/blueprint_alignment/audit_v2.0_blueprint.md`
- `evidence/daily_reports/YYYY-MM-DD_delivery_log.json` (Debug 401)
