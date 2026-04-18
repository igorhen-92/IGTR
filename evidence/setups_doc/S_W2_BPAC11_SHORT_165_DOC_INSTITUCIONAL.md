# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign BPAC11 SHORT

## Identificação Core
- **Setup ID**: `S_W2_BPAC11_SHORT_165`
- **Setup Version ID**: `15`
- **Status**: `PROD`
- **Ativo**: `BPAC11`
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
- **Sharpe Ratio**: `0.17`
- **Profit Factor**: `1.67`
- **Net Profit (BRL)**: `13334.16`
- **Max Drawdown**: `22.97%`
- **Hit Rate**: `38.6%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:40:03.052015*
