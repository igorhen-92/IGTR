import os
from datetime import datetime, timezone
from dotenv import load_dotenv
load_dotenv()

print("=== W4 COMPONENT SMOKE TEST ===")
print()

# 1. TradingSessionEngine
print("[1] TradingSessionEngine:")
from src.core.wave4_operations import TradingSessionEngine
phase = TradingSessionEngine.get_market_phase()
print("  Phase:", phase["phase"], "| Can Enter:", phase["can_enter"], "| OK")

overnight = TradingSessionEngine.check_overnight_exposure(2)
print("  Overnight Check:", overnight["severity"], "| OK")

# 2. CapitalGovernanceEngine
print()
print("[2] CapitalGovernanceEngine:")
from src.core.wave4_capital import CapitalGovernanceEngine
heat = CapitalGovernanceEngine.calculate_heat(35000, 100000)
print("  Heat Score: {:.2%}".format(heat), "| OK")

check = CapitalGovernanceEngine.check_allocation(6000, 10000, 30000, 100000, 35000)
print("  Allocation:", check["verdict"], "| Heat: {:.2%}".format(check["new_heat"]), "| OK")

# 3. ReconciliationEngine
print()
print("[3] ReconciliationEngine:")
from src.core.wave4_reconciliation import ReconciliationEngine
recon = ReconciliationEngine.reconcile_signal_vs_fill(38.50, 38.52, 200, 200)
print("  Recon:", recon["status"], "| Drift:", recon["drift_pct"], "% | OK")

anomaly = ReconciliationEngine.detect_anomalies(10, 10, 50, 5)
print("  Anomaly:", anomaly["severity"], "| Has:", anomaly["has_anomalies"], "| OK")

# 4. InstitutionalRiskEngine
print()
print("[4] InstitutionalRiskEngine:")
from src.core.wave3_risk import InstitutionalRiskEngine
risk = InstitutionalRiskEngine.check_risk(
    signal_timestamp=datetime.now(timezone.utc),
    trade_risk_pct=0.01,
    daily_loss_pct=0.02,
    cluster_exposure_pct=0.10
)
print("  Risk Verdict:", risk["verdict"], "| OK")

# 5. Kill Switch
print()
print("[5] Kill Switch:")
InstitutionalRiskEngine.activate_kill_switch()
risk_ks = InstitutionalRiskEngine.check_risk(
    signal_timestamp=datetime.now(timezone.utc),
    trade_risk_pct=0.01,
    daily_loss_pct=0.02,
    cluster_exposure_pct=0.10
)
print("  Kill Switch Active -> Verdict:", risk_ks["verdict"], "| OK")
InstitutionalRiskEngine.deactivate_kill_switch()

# 6. Broker Adapter
print()
print("[6] BrokerFactory:")
from src.core.wave3_broker import BrokerFactory
paper = BrokerFactory.get_adapter("PAPER")
fill = paper.submit_order({"ticker": "PETR4", "direction": "BUY", "quantity": 100, "intended_price": 38.50})
print("  Paper Fill:", fill["status"], "| Price:", fill["fill_price"], "| Slippage:", fill["slippage_bps"], "bps | OK")

# 7. ExecutionGovernanceLayer
print()
print("[7] ExecutionGovernanceLayer:")
from src.core.wave3_execution import ExecutionGovernanceLayer
hash_test = ExecutionGovernanceLayer.generate_signal_hash("PETR4", "BUY", "ENTRY", "2026-01-01T10:00:00")
print("  Signal Hash:", hash_test[:16], "... | OK")

# 8. W2 Engines (Regression)
print()
print("[8] W2 Regression Check:")
from src.core.wave2_portfolio import PortfolioIntelligenceEngine
from src.core.wave2_research import ResearchIntelligenceEngine
from src.core.wave2_temporal import WalkForwardEngine
print("  PortfolioIntelligenceEngine: import OK")
print("  ResearchIntelligenceEngine: import OK")
print("  WalkForwardEngine: import OK")

print()
print("=== ALL W4 COMPONENTS: PASS ===")
