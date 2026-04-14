# IGTR — TASK MESTRE (Wave 1.6+)

Este é o documento-mãe de rastreamento de execução do IGTR. Nenhuma tarefa deve existir fora deste arquivo.

## 🏛️ Estado Atual e Roadmap

- [x] **Wave 1 — Fundação e Saneamento (v1.0 - 1.2)**
- [x] **Wave 1.3 - 1.4 — Auditoria e Prova Real**
- [x] **Wave 1.5 — Governança de Contratos e Hardening (LOCKED)**
- [x] **Wave 1.6 — Consolidação Mestra e Saneamento Institucional**
- [x] **Wave 1.7 — Validação Operacional Real (D-1, HDF5, E2E)**
- [x] **Wave 1.8 — Correção e Comprovação do Dashboard Local**
- [x] **Wave 1.9 — Relatórios Institucionais D+1 e Carteira Real**
- [x] **Wave 2.0 — Governança Institucional e Saneamento (COMPLETO)**

---

## 🛠️ Pendências Imediatas (Wave 1.6)

### Block A — Consolidação das últimas 72h — COMPLETO
- [x] Mapear arquivos `task.md`, `implementation_plan.md` e `walkthrough.md`.
- [x] Criar tabela de consolidação / mapeamento (`governance/evidence_mapping.md`).
- [x] Gerar arquivos MASTER finais em `/governance/`.

### Block B — Estrutura Padronizada — COMPLETO
- [x] Criar diretório `/governance/` e subpastas (`adr`, `archive`).
- [x] Criar diretório `/evidence/`.
- [x] Criar diretório `/runbooks/`.
- [x] Criar diretório `/docs/blueprint_alignment/`.
- [x] Mover artefatos antigos para `/governance/archive/`.

### Block C — Auditoria Geral contra o Blueprint (v5) — COMPLETO
- [x] Rodar auditoria ampla de aderência (`docs/blueprint_alignment/audit_v2.0_blueprint.md`).
- [x] Classificar domínios: Daten, Libs, Features, Radars, Setups, Ranking, Gov, SRE.

### Block D — ADR OBRIGATÓRIO (Histórico) — COMPLETO
- [x] Registrar ADRs para Wave 1.1 a 1.5 (`governance/adr/0005-0009`).
- [x] Localizar gaps de decisão sem registro.

### Block E-F — MCP / Telegram / Dashboard / Render — COMPLETO
- [x] Verificar estado atual da integração Telegram/Make (Debug 401).
- [x] Formalizar plano para Render no Plan Mestre (`governance/render_mcp_transition_plans.md`).
- [x] Auditoria de "Shadow Data" no Dashboard. (Wave 1.7)

### Block M — Correção do Dashboard (Wave 1.8) — IMPLEMENTADO E COMPROVADO
- [x] Diagnóstico da falha de inicialização do `start_igtr_sovereign.bat`.
- [x] Correção: removida importação morta `TickIngestionManager` de `app.py`.
- [x] Correção: adicionada classe `SovereignSetupList` em `contracts.py`.
- [x] Correção: `.bat` reescrito com `PYTHONIOENCODING=utf-8` + uvicorn direto.
- [x] Evidência física gerada em `/evidence/` (3 arquivos).
- [x] Confirmação HTTP 200 em `http://127.0.0.1:8000`.
- [x] Log: `✅ Sistema Pronto. 70 setups carregados. Application startup complete.`

### Block G — 10 Rodadas de Auditoria das Bibliotecas — COMPLETO
- [x] Rodada 1-10 de revisão profunda (`evidence/library_audit_full_10_rounds.md`).

### Block H-I — Governança e Policy
- [ ] Formalizar padrão LOCKED / STABLE / EXPERIMENTAL.
- [ ] Formalizar Política de Versionamento GitHub.

### Block J-K — Parecer Conselho e Diretoria — COMPLETO (Dual Audit)
- [x] Gerar Parecer institucional Interno (`governance/internal_council_review_w2.md`).
- [x] Gerar Parecer institucional Externo (`governance/external_sovereign_review_w2.md`).
- [x] Implementar Logical Freeze (`setups_prod.json`).

### Block N — Relatórios Institucionais (Wave 1.9) — COMPLETO
- [x] Geração de relatórios D+1 e Carteira R$ 15k.

### Block O — Saneamento Institucional (Wave 2.0) — COMPLETO
- [x] Mover todos os arquivos `.md` legados para `governance/archive/`.
- [x] Consolidar tabelas de histórico nas últimas 72h.
- [x] Criar Quadro de Pareceres do Conselho e Diretoria (`board_director_reviews.md`).
- [x] Registrar ADRs retroativos (0005 a 0009).

### Block P — Módulo de Revisão e Aprendizado Contínuo — COMPLETO
- [x] Implementar `src/core/setup_review_manager.py`.
- [x] Gerar métricas automatizadas (PF, WR, Sharpe, etc.) por setup/ativo.
- [x] Implementar lógica de sugestão de melhorias e filtros de regime.
- [x] Implementar Gate de Promoção de Setups (OOS Evidence + Change Request).

### Block Q — Entrega Real Telegram/Make — COMPLETO
- [x] Implementar `requests.post` seguindo ADR 0010 (timeout=30s, JSON puro).
- [x] Capturar log técnico em `evidence/telegram/test_runs.json`.
- [x] Obter confirmação real do usuário no Telegram (Status: 200).
- [x] Eliminar erro 401 no Webhook.
- [x] Evidências Físicas: `evidence/telegram/`, `evidence/daily_reports/`.

---

## 📚 Histórico Consolidado

### Wave 1.5 — Hardening
- [x] Implementação de `src/core/contracts.py` (Pydantic).
- [x] Hardening de `sinais_pro`, `qualidade_pro`, `robustez_pro`, `avaliacao_pro`.
- [x] Criação do Gate Institucional `src/scripts/institutional_e2e_gate.py`.
- [x] Prova Física Master gerada em `Docs/evidence/`.
- [x] Versionamento v1.5.0 ativado.

### Wave 1.7 — Validação Operacional Real
- [x] 80 ativos auditados na base HDF5 (`evidence/asset_integrity_report_v1.7.csv`).
- [x] Sincronismo D-1 confirmado: fechamento **2026-04-01 16:00**.
- [x] E2E Gate rodado sobre dados reais (não sample JSON).

### Wave 1.8 — Dashboard Fix
- [x] 3 causas raiz identificadas e corrigidas (TickIngestionManager, SovereignSetupList, UnicodeEncodeError).
- [x] Evidências: `evidence/log_dashboard_start.txt`, `dashboard_response.txt`, `env_check.txt`.
- [x] Dashboard confirmado: **HTTP 200 / 70 setups / Application startup complete**.

### Wave 1.9 — Relatório Diário / Carteira R$ 15k
- [x] Seleção automatizada de 8 ativos com melhor Score Composto.
- [x] Gerador de relatórios JSON + Playbook de Execução profissional.
- [x] Template de validação D+1 gerado automaticamente.
- [x] Payload Telegram pronto para Make.com.
- [x] Evidências: `evidence/daily_reports/2026-04-01.json`, `2026-04-01_telegram_payload.txt`.
