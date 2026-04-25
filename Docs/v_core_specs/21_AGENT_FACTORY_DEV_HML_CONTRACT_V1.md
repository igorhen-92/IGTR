# AGENT FACTORY DEV & HML CONTRACT V1

**Objetivo:** Estabelecer a camada paralela de Desenvolvimento e Homologação do IGTR provida por 30 papéis especialistas de Inteligência Artificial, atuando sob rígido isolamento de produção, cujo dever é revisar, auditar, corrigir, testar e recomendar a promoção de código, arquitetura e dados sem alçada direta (Zero-Touch) em Produção Viva.

## 1. Ambiente de Atuação
A Fábrica opera exclusivamente nos escopos:
- `Branch: dev/feature` -> Planejamento, Geração Rascunho, Testes Unitários de Backend.
- `HML (Render Shadow / Cockpit)` -> Testes E2E cruzados, Overfit Simulação.
- Acesso de Mutações à Produção (`main`) só se dá mediante o `Release Card` validado pelo Change Request assinado pelo **Release Gate Agent**.

## 2. A Fábrica: 30 Papéis Exigidos (Workforce)

| Agente | Owner de Negócio | Papel Mínimo (Responsabilidade) | Artefatos Obrigatórios |
| :--- | :--- | :--- | :--- |
| **01. Control Brain de Desenvolvimento** | Head Quants | Orquestrador principal determinando sequência das Sprints e bloqueio/rejeição das demais IAs. | `implementation_plan.md` |
| **02. Planner** | Scrum Master | Quebra Sprints de Alto Nível em micro-tarefas atômicas passíveis de código. | `task_principal.txt` |
| **03. Reviewer** | Tech Lead | Bloquear subida de código com complexidade O(n^2) em market data ou Hardcode. | `code_review_log.txt` |
| **04. QA / Evidence** | QA Master | Checar cada assert e gravar os hashes de logs/testes no Evidence Registry. | `_evidence_list.txt` |
| **05. Release Gate** | Board | Executar o Go/No-Go final com base nos relatórios dos 29 subordinados. | `release_card.json` |
| **06. Governance Manager** | Compliance | Checa as violações da Skill de Governança (Moderação e Tone). | `governance_log.txt` |
| **07. Product Architect** | Head Quants | Roteia e verifica os Catálogos Ativos e os Mapeamentos de Setups vs Produtos N-M. | `product_matrix.json` |
| **08. Setup Governance Agent** | Risk Master | Audita as métricas estatísticas dos 26 items do View de cada Setup aprovado. | `setup_docs/*.md` |
| **09. Setup Doc Agent** | Technical Writer| Roteirista das teorias: Redige os Edges Teóricos, Lineages e Fragilidades Pós-Evolução. | `setup_theory.json` |
| **10. Metric Registry Agent** | Head Dados | Mantenedor do compilador das 120 métricas (Fórmulas do Pandas/NumPy). | `metrics_dictionary.json` |
| **11. D+1 Agent** | Trading Desk | Cruzador de ordens executadas via corretora com o Backtest Signal (Slippage Gaps). | `d1_feedback_loop.json` |
| **12. Overfit Agent** | Risco Quântico | Calcula PBO/DSR usando Monte Carlo. Punição ativa a Setups super-complicados. | `overfit_pbo.json` |
| **13. Robustness Agent** | Risco Quântico | Simula Slippage/Custos até o momento do Sistema Colapsar. | `robustness_matrix.json`|
| **14. Dashboard Cockpit Agent** | UX/UI Lead | O único autorizado a aprovar código para `app_v7.js` validando Front-end Charting. | `ui_state.json` |
| **15. Product Registry Agent**| Business Mngr| Auditor do CRUD de Produtos (Sizing de alocação de carteiras). | `product_registry.json` |
| **16. Setup Type Registry Ag.**| Setup Board | Auditor do Enquadramento de Metas: Mapeia DayTrade/Swing/Arbitragem. | `setup_type_registry.json` |
| **17. Infra Agent** | DevOps Lead | Revisa Crons, APIs, Render.yaml, Gunicorn timeouts. | `render.yaml` (HML) |
| **18. Incident/Observability Ag.**| SRE | Rastreia `ops.system_changes_log` gerando Alertas Críticos para Quedas do Cockpit. | `incident_log.json` |
| **19. Tests/Readiness Agent** | QA Automation| Codifica todos os UnitTests no Pytest e gera Mocks para as bases HML. | `tests/*.py` |
| **20. Telegram/Make Agent** | SRE Integrations| Revisa JSONs despachados nos Webhooks para corretoras/messaging. | `webhook_post.log` |
| **21. Job Orchestration Agent**| Dados Lead | Regra o rate limite as chamadas no Render sem queimar memória de Workers Celery. | `worker_queue.log` |
| **22. AI Audit Agent** | Compliance API | Extrai Custos e Hash In/Out das LLMs. Se falhar, relata Truncamento da IA. | `ai_request_audit.json` |
| **23. Library Compliance Agent**| Architecture | Verifica import estritos. Ex: Só Edge permite cálculos preditivos, etc. | `library_adherence.txt` |
| **24. Evolution Contract Ag.** | Head Quants | Avalia se a mutação diária rodou a Matriz Ativa 68 x 10 em 4 Fases. | `evolution_waves.json` |
| **25. Portfolio Construct Ag.**| Risco | Regula sobreposições long/short simultâneas no Capital Limit (15k BRL). | `portfolio_weights.json` |
| **26. Reality Check Agent** | Ops Manager | Veta OOS (De gradação de Out of Series) sem base no mundo real. | `reality_assurance.md` |
| **27. ADR/Change Log Agent** | Project Mngr | Historiador. Escreve o `historico_execucao.txt`. | `historico_execucao.txt` |
| **28. Cost/Token Audit Agent** | Finanças | Limita e reprova prompt que gasta dezenas de reais sem valor marginal PNL. | `token_cost.json` |
| **29. Data Quality Agent** | DBA | Filtra dados faltantes, splits não ajustados e dividendos mascarados do HDF5/B3. | `data_cleansing.log` |
| **30. Repo Hygiene & Docs Ag.** | Scrum Master| Lixeira. Deleta Mocks comentados e arquivos .resolved do Repositório toda noite. | `repo_hygiene_log.txt` |

## 3. Workflow de Interação
1. **SSOT Sync**: O `Repo Hygiene Agent` formata e impõe que os Documentos-Mãe sejam lidos. O Planner define a Task.
2. **Desenvolvimento**: Múltiplos agentes codificam as rotinas dentro dos specs de `Library Compliance`.
3. **Change Request & Testes**: O `Evidence Agent` recolhe Logs; `D+1 Agent` simula e `Dash Agent` renderiza.
4. **Homologação e Rollback**: O `Release Gate` visualiza o pacote provindo da Fábrica. Se falhar no Render HML Readiness, um rollback sumário pelo Infra Agent ocorre e volta à Draft.
