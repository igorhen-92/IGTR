# IGTR: MASTER PLAN V6 (PRODUÇÃO & INDEPENDÊNCIA SOBERANA)
*Documento Arquitetural, Diagnóstico e Roadmap Executivo - REVISÃO FINAL*

---

## BLOCO 1 — DIAGNÓSTICO DO BI ATUAL E PARADIGMA
- **Diagnóstico**: A arquitetura SPA SPA (Single Page Application) com abas isoladas estabeleceu um padrão funcional de Hedge Fund. Porém, a interface é primariamente um "analisador percentual". Investidores institucionais pensam em caixas e exposição de capital real.
- **Transição**: O BI disparará alertas reais para o Telegram e interagir com o Make, não agindo apenas como painel histórico.
> **Critério de Aceite**: Novo BI rodando sem referências a design genérico, focando em setup.
> **Evidência/Teste**: Navegação completa nas 8 abas fluida e validada visualmente.
> **Gap Bloqueante**: UI com bugs de estado ou abas quebradas.

## BLOCO 2 — LOCALIZAÇÃO COMPLETA PARA PORTUGUÊS
- **Ação**: Todo o sistema passará por um processo de "PT-BR Institucional". Mapeamento de abas: Resumo Executivo, Curva de Performance, Dispersão de Ativos, Resiliência a Regimes, Qualidade de Execução (MAE/MFE), Protocolo de Risco, Robusteza Simétrica, Parecer de Governança.
> **Critério de Aceite**: Nenhum texto do LLM Curation em Inglês.
> **Evidência/Teste**: Geração de parecer executivo da Setup Factory 100% em PT-BR.
> **Gap Bloqueante**: Prompts LLM misturando EN/PT na mesma frase.

## BLOCO 3 — CAMADA MONETÁRIA EM REAIS (BRL)
- **Ação**: Injetar métricas absolutas em R$ (Ex: Drawdown `-R$ 3.400,00`, Lucro Médio `R$ 450,00`).
> **Critério de Aceite**: Gráficos e painéis possuindo dados cruzados de % e R$.
> **Evidência/Teste**: Curva de Equity exibindo eixo Y formatado em R$.
> **Gap Bloqueante**: Ausência do cálculo de risco absoluto projetado.

## BLOCO 4 — EXPANSÃO DAS ABAS DE ANÁLISE DE SETUP
- **Ação**: Adicionar densidade. *Visuais exigidos:* Gauge Score, Curva Area Chart (Performance), Heatmap (Região vs Ativo), Radar (Regimes), Scatter Plot (MAE/MFE), Terminal Readout (Governança).
> **Critério de Aceite**: Múltiplos painéis e gráficos por aba.
> **Evidência/Teste**: Aba de Robusteza gerando BarChart In-Sample + Análise OOS.
> **Gap Bloqueante**: Aba contendo apenas um número estático isolado.

## BLOCO 5 — NOVAS MÉTRICAS E VISUAIS OBRIGATÓRIOS
- **Ação**: Integração de Profit Factor, Payoff Ratio, Recovery Time, Overfit Gap Score e estabilidade K-Means.
> **Critério de Aceite**: Motor Python calculando estritamente essas features do dataset.
> **Evidência/Teste**: Unit test confirmando precisão do cálculo de Payoff e Hit Rate.
> **Gap Bloqueante**: Falta de precisão nos cálculos monetários.

## BLOCO 6 — AGENTANALYTICS EVOLUÍDO
- **Ação**: O agente atua como curador e emissor de relatórios diários em PT-BR assinados pelas "vozes" da Diretoria.
> **Critério de Aceite**: O BI deve *explicar* problemas (ex: "Falha abrupta em regime de VIX").
> **Evidência/Teste**: Renderização do painel azul no Dashboard com a análise profunda.
> **Gap Bloqueante**: Saída vazia ou puramente genérica do AgentAnalytics.

## BLOCO 7 — SETUP FACTORY EXPANDIDA (500+ TESTES E DIVERSIDADE)
- **Motor Evolutivo e Diversidade**: 500 gerações. Gatilho brutal de Overfit (IS/OOS gap > 25%). **Ação Crítica:** Sistema penalizará clusters clonados. O K-Means filtrará correlações lineares extremas >75% para blindar a diversificação institucional.
> **Critério de Aceite**: O factory recusa mutações altamente similares.
> **Evidência/Teste**: Logs evidenciando "Mutações Descartadas: Alta Correlação (Clone)".
> **Gap Bloqueante**: Geração de 10 setups que operam idênticos na mesma barra.

## BLOCO 8 — TELEGRAM BIDIRECIONAL + MAKE GATEWAY
- **Ação**: Tráfego *Igtr -> Make -> Telegram -> Make -> Igtr*. Payload HTTP robusto operando como Crontab (08h às 18h).
> **Critério de Aceite**: Webhooks processando retorno de botões Inline do Telegram.
> **Evidência/Teste**: Log de "STATUS: APROVADO PELO DIRETOR [TG_ID]".
> **Gap Bloqueante**: Loop infinito de retries por erro 500 no Make.

## BLOCO 9 — FRONT WEB OPERACIONAL (DESKTOP + MOBILE)
- **Stack Final**: FastAPI (Backend) + Jinja2/HTML5 (Base) + Alpine.js/VanillaJS (Global State Management) + ApexCharts (Visual) + Tailwind/Custom CSS Responsivo.
- **Componentes Mínimos**: Autenticação Básica (Hardcoded AuthToken no .env), Grid Flex-Col (Mobile-First Responsiveness).
- **Contrato de Dados**: Endpoints assíncronos `/api/v5/setups` retornando JSON estrito validado por Pydantic.
> **Critério de Aceite**: SPA sem nenhum recarregamento (page reload) durante o uso.
> **Evidência/Teste**: Acesso total via browser Web/Mobile (127.0.0.1 ou Ngrok).
> **Gap Bloqueante**: Quebra de layout no Mobile.

## BLOCO 10 — INFRAESTRUTURA ONLINE E SOBERANIA REAL
- **Ação**: Dockerização, Tracing Organizacional, Exponential Backoffs e Daemon Self-Healing.
> **Critério de Aceite**: Componente de auto-recuperação (Liveness Probe em background).
> **Evidência/Teste**: Matar o processo principal de dados e colher alerta Telegram e auto-restart.
> **Gap Bloqueante**: O sistema paralisar em silêncio caso a internet oscile.

## BLOCO 11 — ROADMAP CONSOLIDADO E EXECUÇÃO
`Execução IMEDIATA: Front Web, PT-BR e Camada Monetária.` -> `Trabalho em BG: Factory 500.` -> `Pré-Deploy: Telegram Bidirecional e Tracing.` -> `Go-Live.`

## BLOCO 12 — VEREDITO FINAL E GO-LIVE GATE CHECKLIST
O sistema não estará entregue sem a validação do Checklist final.

---

## ⚡ PARTE 2: EXIGÊNCIAS FINAIS DE PRODUÇÃO (BOARD OF DIRECTORS)

### A. Contrato de Comunicação (Make + Telegram)
- **JSON Schema do Payload (Igtr -> Make)**: `{"idempotency_key": "uuid()", "type": "ENTRY_ALERT", "context": {"asset": "PETR4", "setup_id": "STP-9", "score": 92, "financial_risk_brl": 500.0, "reasoning": "[LLM_PT_BR]"}}`
- **Idempotency**: Chaves SHA256 baseadas no `asset+setup_id+date`. O Make bloqueará duplicatas da mesma hora.
- **Retries de Rede**: Async httpx com `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))`.
- **Eventos Suportados**: `ENTRY_REQUEST` (Requer Botões Inline), `CRITICAL_WARN` (Apenas texto), `SLOT_UPDATE_HOURLY` (Relatório Silencioso).

### B. SLA e Operação dos LLMs (Produção)
- **OpenAI GPT-4o-Mini**: Utilizado exclusivamente para Curadoria de Parecer Executivo (Aritmética complexa e julgamento do AgentAnalytics). Motivo: Raciocínio superior.
- **Google Gemini-1.5-Flash**: Utilizado exclusivamente para Parses sintáticos, formatação de logs e Fallback (Backup caso a OpenAI sofra rate-limit). Motivo: Altíssima velocidade e baixo custo.
- **Retries e Timeouts**: Mínimo de 10s timeout de rede. Fallback cross-provider ativado. Falha de LLM bloqueia exibição de texto, mas recai imediatamente em regra de segurança (veto default).
- **Auditoria**: Todo token trafegado será salvo em `LLM_AUDIT.log`.

### C. GATE FINAL DE PRODUÇÃO (GO-LIVE CHECKLIST)
Antes de declarar "PRONTO PARA PRODUÇÃO", os seguintes gates precisam estar **100% Auditados (Cor Verde)**:
- [ ] **BI Online (Front Acessível Web/Mobile)**: FastAPI hospedado, CSS responsivo ativado.
- [ ] **Data visualization & Monetário R$**: ApexCharts renderizando KPIs, Abas, Regimes e Heatmaps em BRL e R$.
- [ ] **Telegram Bidirecional**: Respostas via botões In-Line acionando rotinas no código IGTR em background via webhook.
- [ ] **Make.com Gateway Ativo**: Frequência horária validada garantindo Idempotência.
- [ ] **Setup Factory (500+ Gens com K-Means)**: Diversidade multicorrelacional garantida e relatórios sem overfit.
- [ ] **Observabilidade Ativa**: Liveness probes enviando pings vitais com logs estruturados.
- [ ] **Retries / Self-Healing**: Resiliência testada (simulação de falha de conexão restabelecida sem freeze do PID).
- [ ] **Secrets de Prod**: Base limpa, variáveis de ambiente seguras (`.env`) processadas por Pydantic.
- [ ] **Scheduler Contínuo**: Ausência física de prompts humanos (anti-Gravity) na execução natural do motor.
- [ ] **Evidência Real Ponta a Ponta**: Um processo vivo coletando dado, validando num cluster k-means, postando num BI acessível e engatilhando um pedido no Telegram.

**STATUS GERAL: APROVADO PARA MÃO NA MASSA. RUMO À PRODUÇÃO.**
