# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign BPAC11 LONG

## Identificação Core
- **Setup ID**: `S_W5_BPAC11_LONG_284`
- **Setup Version ID**: `38`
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
- **Sharpe Ratio**: `0.24`
- **Profit Factor**: `2.11`
- **Net Profit (BRL)**: `5981.3`
- **Max Drawdown**: `13.18%`
- **Hit Rate**: `36.92%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:40:50.103943*
