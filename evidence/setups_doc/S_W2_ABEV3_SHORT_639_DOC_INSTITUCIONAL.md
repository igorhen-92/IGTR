# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign ABEV3 SHORT

## Identificação Core
- **Setup ID**: `S_W2_ABEV3_SHORT_639`
- **Setup Version ID**: `17`
- **Status**: `PROD`
- **Ativo**: `ABEV3`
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
- **Profit Factor**: `1.68`
- **Net Profit (BRL)**: `8735.6`
- **Max Drawdown**: `17.14%`
- **Hit Rate**: `34.19%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:40:06.551280*
