# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign MGLU3 SHORT

## Identificação Core
- **Setup ID**: `S_W5_MGLU3_SHORT_23`
- **Setup Version ID**: `35`
- **Status**: `PROD`
- **Ativo**: `MGLU3`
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
- **Sharpe Ratio**: `0.28`
- **Profit Factor**: `2.32`
- **Net Profit (BRL)**: `14851.83`
- **Max Drawdown**: `9.48%`
- **Hit Rate**: `48.67%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:40:43.904021*
