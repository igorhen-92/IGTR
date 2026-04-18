# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign BBDC3 SHORT

## Identificação Core
- **Setup ID**: `S_W1_BBDC3_SHORT_364`
- **Setup Version ID**: `11`
- **Status**: `PROD`
- **Ativo**: `BBDC3`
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
- **Sharpe Ratio**: `0.16`
- **Profit Factor**: `1.67`
- **Net Profit (BRL)**: `16923.72`
- **Max Drawdown**: `17.92%`
- **Hit Rate**: `41.47%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:39:54.854299*
