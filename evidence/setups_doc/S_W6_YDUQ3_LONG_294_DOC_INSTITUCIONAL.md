# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign YDUQ3 LONG

## Identificação Core
- **Setup ID**: `S_W6_YDUQ3_LONG_294`
- **Setup Version ID**: `46`
- **Status**: `PROD`
- **Ativo**: `YDUQ3`
- **Owner**: `IGTR Institutional Engine`

## Lógica Operacional
- **Objetivo**: Ineficiência estrutural de VWAP em ativos de média cap.
- **Lógica de Entrada**: `VWAP_INST_DRIVE`
- **Lógica de Saída**: `Time-Stop Adaptive`
- **Regimes Alvo**: ` बुल (Bullish) Drive`
- **Regimes Proibidos**: `Sideways (Low Volatility)`
- **Ordem de Execução**: `Sequential Validation -> Entry -> Multi-Layer Exit`

## Auditoria de Risco
- **Riscos**: `Slippage estrutural, Liquidez intradiária`
- **Falhas Conhecidas**: `Slippage em gap de abertura; Low liquidity drift.`

## KPIs Institucionais (D-730 Metrics)
- **Sharpe Ratio**: `0.1`
- **Profit Factor**: `1.31`
- **Net Profit (BRL)**: `28113.19`
- **Max Drawdown**: `10.58%`
- **Hit Rate**: `56.53%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:41:07.136441*
