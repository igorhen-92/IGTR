# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign B3SA3 SHORT

## Identificação Core
- **Setup ID**: `S_W1_B3SA3_SHORT_104`
- **Setup Version ID**: `8`
- **Status**: `PROD`
- **Ativo**: `B3SA3`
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
- **Sharpe Ratio**: `0.14`
- **Profit Factor**: `1.49`
- **Net Profit (BRL)**: `7799.59`
- **Max Drawdown**: `33.14%`
- **Hit Rate**: `43.8%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:39:49.114792*
