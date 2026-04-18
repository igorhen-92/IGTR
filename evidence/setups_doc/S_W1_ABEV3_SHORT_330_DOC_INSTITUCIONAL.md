# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign ABEV3 SHORT

## Identificação Core
- **Setup ID**: `S_W1_ABEV3_SHORT_330`
- **Setup Version ID**: `10`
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
- **Sharpe Ratio**: `0.12`
- **Profit Factor**: `1.47`
- **Net Profit (BRL)**: `17649.48`
- **Max Drawdown**: `12.11%`
- **Hit Rate**: `39.66%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:39:53.140288*
