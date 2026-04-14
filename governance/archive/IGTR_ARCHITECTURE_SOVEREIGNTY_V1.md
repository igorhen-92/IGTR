# IGTR_ARCHITECTURE_SOVEREIGNTY_V1

Este documento estabelece o Data Contract exigido pela Diretoria e comprova o isolamento do Pipeline operacional perante o Antigravity.

## BLOCO 2 & 12 - PIPELINE SOBERANO OBRIGATÓRIO (SOURCE OF TRUTH)

A dependência do AI como driver lógico está desmantelada. O ciclo IGTR agora corre em via expressa:

1. **Backtest (Fábrica / Dados Brutos)**
2. **BACKTEST_AND_METRICS_ORCHESTRATOR_V1 (Motor)** -> Efetua 12 passos (IS/VAL/OOS, Scoring e Regimes).
3. **DATA_COMPLETENESS_VALIDATOR (Risk/Sizer)** -> Gera Alocação de Top 5 sob Teto Sim. 20k. Rejeita nulos. 
4. **Persistência / HML/PROD (JSON)** -> Somente JSONS blindados salvos.
5. **API v14 (FastAPI)** -> Servidor despacha carga assíncrona cacheada.
6. **Dashboard UI (app_v7)** -> Meramente renderiza o JSON. Zero *silent fallbacks* ('--').

## BLOCO 3 - DATA CONTRACT VERSIONADO (V14.8-SOVEREIGN)

O contrato de dados em esquema relacional mapeando obrigatórios (`required_fields`), traduzidos para a engine:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Configuração Institucional IGTR Elite",
  "type": "object",
  "required": [
    "net_profit_brl",           // pnl_liquido
    "trade_count",              // trades
    "winrate_pct",              // winrate
    "sharpe_ratio",             // sharpe
    "max_dd_pct",               // max_dd
    "expectancy_brl",           // expectancy
    "multi_metric_score",       // score
    "monthly_profit_avg_brl",   // lucro_mensal
    "forward_12m_profit_brl",   // projecao_12m
    "sizing_analysis",          // obj: capital_trade, lote, max_20k
    "regime_analysis",          // obj: regimes
    "overfitting_risk_pct",     // overfitting
    "robustness_score",         // robustez
    "status", "asset", "timeframe", "id"
  ]
}
```

### PROVA DE INDEPENDÊNCIA (Antigravity banido):
- O backtest roda e salva JSON puramente pelo interpretador Python (Orchestrator).
- Métricas e Score rodados no motor em Python.
- Dashboard roda Node/React HTML client-side.
- Telegram post via biblioteca `urllib` nativa Python para webhook.
- O Agente Antigravity é agora apenas um *developer-tool*, não participa do *runtime business logic*. Misto encerrado.
