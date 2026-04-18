# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign PETR4 SHORT

## Identificação Core
- **Setup ID**: `S_W1_PETR4_SHORT_201`
- **Setup Version ID**: `9`
- **Status**: `PROD`
- **Ativo**: `PETR4`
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
- **Sharpe Ratio**: `0.11`
- **Profit Factor**: `1.42`
- **Net Profit (BRL)**: `14197.4`
- **Max Drawdown**: `21.92%`
- **Hit Rate**: `37.72%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:39:51.429326*
