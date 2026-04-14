# Governance Decisions Log
_Decisions that shape the Business Rules and Hard Thresholds of the Quant Engine._

## [DECISION-001]
- **Target:** Sharpe Proxy Floor
- **Value:** `0.5`
- **Rationale:** Any setup producing a return/risk ratio lower than 0.5 is systematically rejected to prevent extreme tail-risk exposure during Black Swan events. This defines the absolute minimum acceptable asymmetry for Capital deployment.

## [DECISION-002]
- **Target:** Variance Filter Standard Deviation
- **Value:** `1.0`
- **Rationale:** Setups dependent on a single outlier trade (curve-fitted) exhibit high rolling variance. A limit of 1.0 STD on rolling PnL locks the AgentAlpha behavior against fragile edges.
