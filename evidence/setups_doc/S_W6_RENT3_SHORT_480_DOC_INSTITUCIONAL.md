# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign RENT3 SHORT

## Identificação Core
- **Setup ID**: `S_W6_RENT3_SHORT_480`
- **Setup Version ID**: `51`
- **Status**: `PROD`
- **Ativo**: `RENT3`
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
- **Sharpe Ratio**: `0.34`
- **Profit Factor**: `2.97`
- **Net Profit (BRL)**: `7889.06`
- **Max Drawdown**: `4.92%`
- **Hit Rate**: `42.31%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:41:16.964652*
