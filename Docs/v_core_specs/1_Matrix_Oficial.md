# MATRIZ OFICIAL: SETUP x BIBLIOTECA x ORDEM x VERSÃO x STATUS

## 1. Mapeamento de Ordem de Execução Curada
O sistema deve OBRIGATORIAMENTE seguir esta cadeia. Nenhum setup pode pular etapa.

| Ordem | Biblioteca | Status de Versão Base | Inputs | Outputs Chave |
|-------|------------|-----------------------|--------|---------------|
| 1 | AdaptadorMercadoPro | V1_ESTRUTURAL | market_id, asset_class | sessionModel, tickModel |
| 2 | PerfilEstrategiaPro | V1_ESTRUTURAL | project_id, horizon | \StrategyDoctrinePack\ |
| 3 | SinaisPro | V1_LEGACY_PORT | Preço, Vol | entryPlan, stopPlan, família |
| 4 | MacroContextoPro | V1_ESTRUTURAL | benchmark, juros | macroRiskState |
| 5 | ContextoGrupoPro | V1_ESTRUTURAL | group_proxies | groupStrength |
| 6 | ContextoPro | V1_LEGACY_PORT | Preço, session | tradeContextClass, fragilityState |
| 7 | QualidadePro | V1_ESTRUTURAL | (Sinais+Macro+Ctx) | qualityScore, continuationScore |
| 8 | AvaliacaoPro | V1_ESTRUTURAL | quality_pack | allowTrade, decisionConfidence |
| 9 | PoliticaRiscoPro | V1_ESTRUTURAL | conf, cap | riskBudget, hardCapTrade |
| 10 | PoliticaParametrosPro | V1_ESTRUTURAL | stop/tp legados | stopEfetivo, tpEfetivo |
| 11 | ExecucaoPro | V1_SHADOW | trade_obj | tradeState (state machine) |
| 12 | SaidasPro | V1_ESTRUTURAL | quality, state | exitPlan, exitUrgency |
| 13 | RegistrosPro | V1_ESTRUTURAL | snapshot final | EvidencePack, payload JSON |
| 14 | RobustezPro | V1_LAB_NUCLEUS | result_trades | robustnessScore |
| 15 | OverfitPro | V1_LAB_NUCLEUS | result_trades | generalizationScore |
| 16 | AblationPro | V1_LAB_NUCLEUS | code_variant | removalDamageScore |
| 17 | PesquisaPro | V1_LAB_NUCLEUS | hypotesis | rule_pack |
| 18 | AtribuicaoPro | V1_LAB_NUCLEUS | result_trades | edge_origin |
| 19 | ValidPoliticaPro | V1_ESTRUTURAL | lab_reports | validity_status (aprovado) |
| 20 | RegistroSetupsPro | V1_ESTRUTURAL | setup_obj | persistência db |
| 21 | PoliticaMetricasPro | V1_ESTRUTURAL | trades_hist | metric_logs |
| 22 | PoliticaPublicacaoPro | V1_ESTRUTURAL | report | payload_render |
| 23 | PublicacaoPro | V1_ESTRUTURAL | payload | API/Make Event |

## 2. Matriz Cruzada de Status Atual (Snapshot)
- **V1_LEGACY_PORT**: Adaptações fiéis do PineScript, aguardando desmembramento V-Core puro.
- **V1_ESTRUTURAL**: Camadas V-Core 100% nativas em Python, respeitando o Blueprint Universal.
- **V1_LAB_NUCLEUS**: Mecânica de laboratório apenas (Sem deploy em runtime D+0 live tracking passivo ainda).
