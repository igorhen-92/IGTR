# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign CCRO3 SHORT

## Identificação Core
- **Setup ID**: `S_W4_CCRO3_SHORT_439`
- **Setup Version ID**: `31`
- **Status**: `PROD`
- **Ativo**: `CCRO3`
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
- **Profit Factor**: `1.48`
- **Net Profit (BRL)**: `9979.42`
- **Max Drawdown**: `10.07%`
- **Hit Rate**: `41.1%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:40:33.663076*
