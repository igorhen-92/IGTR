# IGTR_RECOVERY_MASTER_TASK_V2
> STATUS: SOBERANO V1 (Executado e Verificado)
> REGRA: Acumulativo, Imutável histórico, Zero Fallbacks (Sem "N/A", "--" ou "undefined").

## BLOCO 1 - REPAROS DE FRONTEND (ZERO UNDEFINED)
- [x] Corrigir erro fatal de runtime (`ReferenceError: random is not defined` / `undefined.substring`).
- [x] Eliminar indicadores `--` forçando tipagem estrita no `app_v7.js`.
- [x] Preencher 100% dos gráficos vazios (Equity, Regime, Distribuição).
- [x] Alinhar as 14 Colunas do Ranking Mestre.

## BLOCO 2 - PIPELINE SOBERANO
- [x] Sincronização de Payload: `app.py` reescrito com cache assíncrono para eliminar Port Binding (8000).
- [x] Prova de Consistência: `app_v7.js` lê diretamente o DB, sem transformações secretas ou mute de erros.

## BLOCO 3 E 4 - CONTRATO DE DADOS & ORQUESTRADOR
- [x] Criar schema rígido (JSON Contract).
- [x] Criar `BACKTEST_AND_METRICS_ORCHESTRATOR_V1` (Engine Python Nativa em `src/orchestrator/engine.py`).
- [x] Criar `DATA_COMPLETENESS_VALIDATOR` para rejeitar setups cegos (Hard fail e sem mocks).
- [x] Recálculo automático dos 12 passos completos na base HML.

## BLOCO 5 - DASHBOARD PREENCHIDO
- [x] 100% KPIs carregados e verificados.
- [x] Gráficos de Perfomance e DNA renderizando sem mock de engine.
- [x] Navegação modal fluida, com explicit error rendering.

## BLOCO 6 E 7 - SCORE MULTI-MÉTRICA E LUCRO MENSAL
- [x] Fórmula com 12 pesos rodando no backend (Sharpe, Profit Factor, Robusteza, Penais de DD/Overfit).
- [x] Exibir Lucro Mensal = PnL Líquido / 24.
- [x] Aplicação do Baseline: Remover/Vetar setups com Lucro < R$ 5.000 mensais (Target Institucional).

## BLOCO 8 E 9 - CAPITAL, LOTE (20K) E COMBINAÇÕES
- [x] Motor de Risco (`risk_manager.py`) limitando exposição agregada a R$ 20.000.
- [x] Cálculo Dinâmico de Lotes por Ativo com base no preço de tela (D-1).
- [x] Dashboard injetado com Painel "Sizing Institucional (20k)".
- [x] Ranking segmentado: "TOP 5 ELITE" classificado por Ativo + Timeframe.

## BLOCO 10 E 11 - SHADOW & TELEGRAM
- [x] Motor de Shadow (`shadow_daily.py`) rodando simulação de trades OOS D-0.
- [x] Integração Real Telegram/Make (`telegram_alert.py`) com webhook POST payload.

## BLOCO 12 A 14 - GOVERNANÇA E PREVENÇÃO
- [x] Prova Documental da Independência (Antigravity banido da engine de runtime).
- [x] Criação da Regra `REC3-REG-001` (Rollback obrigatório em falha de UI/Front).
- [x] Auditoria Transparente de Root Causes entregue e firmada.

## BLOCO 15 - PROVA OBRIGATÓRIA (VISUAL/PROGRAMÁTICA)
- [x] Print do Dashboard limpo (Entregue).
- [x] Setup Detail provando limite 20k, Lote e Projeção e Completude de Dicionários (Ausência de Mock certificada programaticamente).
- [x] Leitura de Logs de Sucesso do Orquestrador (Entregue).
