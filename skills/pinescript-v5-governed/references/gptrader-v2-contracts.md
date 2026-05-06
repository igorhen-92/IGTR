# GPTrader v2 Contracts

## Core architecture

- Main script: source of truth for live trade state, orders, pyramiding, Strategy Tester mirror telemetry, dashboard, and closed trade processing.
- CoreTypesPro: shared constants and structs.
- EntradaPro: pure signal detection and setup taxonomy; no score.
- ContextoPro: local asset context.
- MarketContextPro: benchmark/market context using series passed from the main script.
- HorizonPolicyPro: day trade, intraday runner, swing trade policy.
- RegimePolicyPro: entry, exit, risk, and pyramid policies by asset/market regime.
- ParamPolicyPro: converts base params to effective contextual params.
- QualidadePro: quality, fragility, cost, setup-regime fit, market fit.
- FiltrosPro: soft penalties only.
- GatesPro: hard blocks only.
- ScoringPro: auditable score only, no hard decision authority.
- AvaliadorPro: final entry decision and trade mode.
- PoliticaRiscoPro: qty, risk, exposure, add permission.
- SaidasPro: exit decisions by thesis, regime, MFE, MAE, context, and market.
- ExecManagerPro: JSON payload and alert only.

## Deprecated

- TelemetriaPro: do not import.
- ManutencaoPro: do not import.

## Strategy Tester parity

Official PnL metrics must come from Strategy Tester APIs in the main script. JSON and arrays are not official PnL sources.
