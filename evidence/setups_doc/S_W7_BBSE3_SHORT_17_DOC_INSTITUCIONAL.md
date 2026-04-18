# DOCUMENTAÇÃO INSTITUCIONAL: Elite Sovereign BBSE3 SHORT

## Identificação Core
- **Setup ID**: `S_W7_BBSE3_SHORT_17`
- **Setup Version ID**: `54`
- **Status**: `PROD`
- **Ativo**: `BBSE3`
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
- **Net Profit (BRL)**: `14340.81`
- **Max Drawdown**: `18.69%`
- **Hit Rate**: `38.78%`

## Requerimentos Técnicos
- **Bibliotecas**: `pandas, numpy, ta-lib, igtr-core-v4`
- **Threshold Crítico**: `Max Drawdown > 15% -> SUSPEND`

---
*Gerado em 2026-04-16T08:41:23.529155*
