# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign YDUQ3 LONG

## Identificação Core
- **Setup ID**: `S_W3_YDUQ3_LONG_106`
- **Setup Version ID**: `23`
- **Status**: `PROD`
- **Ativo**: `YDUQ3`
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
- **Profit Factor**: `1.41`
- **Net Profit (BRL)**: `26314.88`
- **Max Drawdown**: `13.15%`
- **Hit Rate**: `55.98%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:40:18.571058*
