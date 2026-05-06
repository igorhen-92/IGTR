---
name: pinescript-v5-governed
description: governed pine script v5 development for gptrader/climb. use when creating, refactoring, reviewing, or auditing tradingview pine script v5 strategies and libraries, especially modular gptrader libraries, strategy tester parity, entry/exit regime policy, json payloads, protected .env usage, claude review, and climb governance workflows.
---

# Pine Script v5 Governed Development

Use this skill to create or review Pine Script v5 code for GPTrader/Climb.

## Mandatory workflow

1. Run the project governance workflow before generating or changing code.
2. Run the project Claude review workflow when available before approving code.
3. Use protected environment variables from the Climb project `.env` only through the project runtime. Never print, copy, serialize, commit, or place secret values in artifacts.
4. Keep TradingView constraints visible during every design decision.
5. Generate libraries as `.txt` files containing Pine Script v5 source.
6. Keep the main GPTrader script under 2,000 lines, target under 1,800.
7. Keep official performance telemetry in the main script and mirror TradingView Strategy Tester values.
8. Never use TelemetriaPro or ManutencaoPro in GPTrader v2.
9. Use ExecManagerPro only for event normalization, JSON payloads, idempotency, and alerts.
10. Review code against the checklists in the references before marking it approved.

## Pine v5 hard rules

- Use `//@version=5`.
- Do not use Pine v6 syntax.
- Do not call `strategy.entry`, `strategy.exit`, `strategy.close`, `strategy.close_all`, or Strategy Tester PnL APIs inside libraries.
- Do not call `alert()` except inside ExecManagerPro.
- Do not hide `request.security` usage inside multiple libraries; collect external series in the main script and pass them to classification libraries.
- Avoid nested ternary chains in business logic.
- Compute `ta.*` series consistently outside branches when required to avoid Pine warnings.
- Treat stop0 as immutable per leg.
- Compute MFE and MAE from the initial leg risk unit.
- Use compact, parseable `strategy.* comment` strings for the Strategy Tester `Sinal` field.

## GPTrader v2 module rule

Libraries calculate. The main script executes and measures. ExecManagerPro communicates.

Allowed library behavior:
- return structs and decisions;
- calculate context, regimes, quality, gates, filters, scores, risk plans, and exit decisions;
- build JSON only in ExecManagerPro.

Forbidden library behavior:
- maintaining live position truth;
- replacing Strategy Tester telemetry;
- executing orders;
- reading or exposing secrets;
- silently normalizing invalid risk to a fake value.

## Required references

Read these references when relevant:

- `references/pine-v5-resource-budget.md` for TradingView limits and project line budget.
- `references/gptrader-v2-contracts.md` for library responsibilities and data contracts.
- `references/pine-v5-review-checklist.md` before approving generated code.
- `references/pine-v5-library-template.md` before generating a new library.
