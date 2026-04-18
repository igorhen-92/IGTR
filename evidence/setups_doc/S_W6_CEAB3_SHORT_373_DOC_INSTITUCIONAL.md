# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign CEAB3 SHORT

## Identificação Core
- **Setup ID**: `S_W6_CEAB3_SHORT_373`
- **Setup Version ID**: `47`
- **Status**: `PROD`
- **Ativo**: `CEAB3`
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
- **Sharpe Ratio**: `0.13`
- **Profit Factor**: `1.49`
- **Net Profit (BRL)**: `5912.56`
- **Max Drawdown**: `11.73%`
- **Hit Rate**: `39.47%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:41:08.703649*
