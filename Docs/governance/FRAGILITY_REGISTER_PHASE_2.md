# FRAGILITY REGISTER - PHASE 2
**Status do Projeto:** Fase 2 Parcialmente Comprovada.
**Objetivo:** Transparência institucional sobre gaps de robustez do algoritmo, pendências arquiteturais da camada Cloud, e limites do simulador de backtest antes da promoção de setups.

| ID | Descrição | Severidade | Bloqueia LAB? | Bloqueia PROD? | Owner | Evidência/Motivo | Plano de Correção | Fase Alvo | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F2-FRAG-001** | Monte Carlo não implementado | Alta | Não | Sim | Quant | Falta de módulo estocástico de reamostragem em `metrics/`. | Implementar embaralhamento de TradeList. | Fase 3 | Aberto |
| **F2-FRAG-002** | PBO (Probability of Backtest Overfitting) não implementado | Alta | Não | Sim | Quant | Métricas de Overfitting Lab só punem complexidade atual. | Integrar Combinatorial Symmetric Cross-Validation (CSCV). | Fase 3 | Aberto |
| **F2-FRAG-003** | Walk-Forward não implementado | Média | Não | Sim | Arquitetura | Pipeline otimiza em bloco único de dados. | Dividir `run_strategy_pipeline` em *In-Sample* iterativo. | Fase 3 | Aberto |
| **F2-FRAG-004** | OOS parcial | Média | Não | Sim | Dados | DSR é penalizado geometricamente por DOF, mas falta o *Data Split*. | Criar split mecânico de dados 70/30 nativo. | Fase 3 | Aberto |
| **F2-FRAG-005** | RETEST/BOPB/BOSCONT/TLBRK não generalizados | Baixa | Não | Não | Quant | Faltam algoritmos de reconhecimento de Pivot Point/Suporte consistentes para D1 automáticos. | Substituir por aproximações de Donchian local. | Backlog | Aberto |
| **F2-FRAG-006** | Robustness Lab incompleto | Média | Não | Sim | QA | Stress em variáveis não implementado. | Simular variações de +/- 10% no ATR Length do *SetupPolicy*. | Fase 3 | Aberto |
| **F2-FRAG-007** | Cobertura de testes ainda pequena | Alta | Não | Sim | QA | Apenas 5 testes unitários de pipeline, falta branch coverage. | Expandir testes para >85% coverage. | Fase 3 | Aberto |
| **F2-FRAG-008** | Render callback/heartbeat não comprovado | Crítica | Não | Sim | Operações | Ausência de ping-pong na infra de Cloud. | Criar microserviço *FastAPI* e healthchecks em `workers/`. | Fase 4 | Aberto |
| **F2-FRAG-009** | Cockpit/Evidence Registry não comprovados | Crítica | Não | Sim | Produto | O painel web de leitura não está consumindo os dados da Fase 2. | Interligar *Cockpit V2* via Supabase SDK. | Fase 4 | Aberto |
| **F2-FRAG-010** | State Machine precisa de stress tests | Média | Não | Sim | QA | Trailing e LockProfit testados num cenário limpo, falta corner-cases (Gaps extremos intra-bar). | Inserir *mocking* de gaps e falhas de liquidez. | Fase 3 | Aberto |
| **F2-FRAG-011** | Dados reais ainda precisam ser validados antes de backtest relevante | Crítica | Sim | Sim | Dados | Usando *sample_ohlcv* (Mocked) nos testes. Falta pipeline real YFinance/B3. | Engatar módulo de ingestão massivo e checagem de buracos nos dados. | Fase 3 | Aberto |
| **F2-FRAG-012** | Produto SWING_TRADE_B3_CURTO_15K precisa de cadastro formal | Alta | Sim | Sim | Produto | Dependente das instâncias em `schemas.py` para vincular ao *ProductPolicy*. | Adicionar Schema e Configuração (Resolvido via Plano de Consolidação). | Fase 2 | Em Andamento |
