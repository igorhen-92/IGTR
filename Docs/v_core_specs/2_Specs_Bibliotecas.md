# SPECIFICACAO INDIVIDUAL DAS 23 BIBLIOTECAS (V-CORE / BLUEPRINT UNIVERSAL)

*(Consolidação Oficial do Blueprint Universal para Antigravity Engineer)*

## 1. AdaptadorMercadoPro
**Missão**: Adaptar o sistema ao mercado, região e microestrutura.
**Inputs**: `market_id, asset_class, venue, timezone, lot_step, cost_model`. 
**Outputs**: `sessionModel, calendarModel, costModel, lotModel, tickModel, MarketConstraintPack`.
**Regras**: Não hardcoder horário ou taxa em nenhuma classe abaixo.

## 2. PerfilEstrategiaPro
**Missão**: Definir a doutrina operacional.
**Outputs**: `StrategyDoctrinePack, strategyHorizonClass, validationBias`.

## 3. SinaisPro
**Missão**: Detectar oportunidades estruturais legadas (IBREAK, EENGULF, etc).
**Outputs**: `entryPlan, stopPlan, triggerQuality, stopPlausibility, família do sinal`.
**Must Not**: Não calcular contexto. Não aprovar trade.

## 4. MacroContextoPro
**Missão**: O ambiente macro ajuda ou atrapalha?
**Outputs**: `macroRiskState, dollarState, ratesState, correlationSupport`.
**Must Not**: Não define score final.

## 5. ContextoGrupoPro
**Missão**: Qualidade da força relativa vs setor/grupo.
**Outputs**: `groupStrength, groupTrend, assetVsGroupStrength`.

## 6. ContextoPro
**Missão**: Agregador de ambiente.
**Outputs**: `trendState, volatilityState, liquidityState, MTF, tradeContextClass, fragilityState, continuationState`.

## 7. QualidadePro
**Missão**: Transformar (Sinais + Macro + Ctx) na Qualidade (Score) real do Trade.
**Outputs**: `qualityScore, fragilityScore, stateConfidence`.
**Must Not**: Não aprova trade, não define tamanho de risco.

## 8. AvaliacaoPro
**Missão**: Biblioteca final de Aceitação.
**Outputs**: `allowTrade, decisionConfidence, decisionClass, rejectReasonPack, premiumCandidate`.
**Must Not**: Não emite a ordem nem mexe no Stop/TP.

## 9. PoliticaRiscoPro
**Missão**: Transformar avaliação em Orçamento (Capital).
**Outputs**: `riskBudget, hardCapTrade, runnerRiskPermission, riskConfidence`.

## 10. PoliticaParametrosPro
**Missão**: Parametrizar a execução sem interagir com máquina de estado.
**Outputs**: `stopAtrMultEfetivo, tp1REfetivo, beAfterTp1Efetivo, trailAtrMultEfetivo`.

## 11. ExecucaoPro
**Missão**: State machine operacional do trade.
**Outputs**: `tradeState, positionState, entryPrice, stopAtual, beArmed`.
**Must Not**: Não gera payload externo.

## 12. SaidasPro
**Missão**: Manutenção, proteção e rescisão de trades vivos.
**Outputs**: `exitPlan, eventCode, exitRegretScore, exitUrgency`.

## 13. RegistrosPro
**Missão**: Snapshot final e rastreabilidade (onde e como envia).
**Outputs**: `EvidencePack, JSON Payload completo (Make), DataIntegrityFlag`.
**Must Not**: Não decide nada, apenas filma e transporta.

*(14 a 23 compõem Infraestrutura de Lab, Robustez e Dashboard Reporting. Seguir pipeline universal).*
