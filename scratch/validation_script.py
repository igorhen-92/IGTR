import sys
import os
import json
import logging
from datetime import datetime
from sqlalchemy import text

sys.path.insert(0, os.path.abspath('.'))

from src.core.database_manager import SovereignDatabaseManager
from src.core.promotion_engine import PromotionEngine
from src.core.ai_research_packet import AIResearchPacketBuilder
from src.core.mortality_funnel import MortalityFunnelEngine
from src.core.indication_engine import IndicationEngine
from src.core.wave3_risk import InstitutionalRiskEngine

logging.basicConfig(level=logging.INFO)

def run_validations():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        report = {"status": "SUCCESS", "validations": {}}
        
        # --- 0. PREPARE MOCK DATA ---
        try:
            # Check/Insert promotion_criteria
            row = session.execute(text("SELECT * FROM igtr.promotion_criteria WHERE is_active = true")).fetchone()
            if not row:
                session.execute(text("""
                    INSERT INTO igtr.promotion_criteria (
                        criteria_id, gate_type, is_active, min_winrate, min_sharpe, min_sortino, 
                        min_pnl_annual_brl, min_profit_factor, max_drawdown_pct, min_sample_size, 
                        require_oos_validation, min_oos_degradation_ratio, require_no_freeze, 
                        require_evidence, require_market_data_fresh, market_data_max_age_hours, owner_id
                    ) VALUES (
                        'CRIT_TEST', 'PROMOTION', true, 0.60, 1.5, 1.0, 
                        40000.0, 1.5, 0.15, 30, 
                        false, 0.8, true, 
                        false, false, 24, 'TEST_OWNER'
                    ) ON CONFLICT DO NOTHING
                """))

            # Insert Base Architecture
            session.execute(text("INSERT INTO igtr.setup_products (product_id, ticker_base, currency, owner_id) VALUES ('VAL_TEST', 'TEST.SA', 'BRL', 'SYSTEM') ON CONFLICT DO NOTHING"))
            session.execute(text("INSERT INTO igtr.setup_types (type_id, product_id, logical_name, owner_id) VALUES ('VAL_TYPE', 'VAL_TEST', 'Test Type', 'SYSTEM') ON CONFLICT DO NOTHING"))
            session.execute(text("INSERT INTO igtr.setup_instances (instance_id, type_id, capital_allocation, max_drawdown_limit, owner_id) VALUES ('VAL_INST', 'VAL_TYPE', 15000, 0.15, 'SYSTEM') ON CONFLICT DO NOTHING"))
            session.execute(text("INSERT INTO igtr.setup_versions (version_id, instance_id, status, parameters_jsonb, owner_id) VALUES ('VAL_VER', 'VAL_INST', 'BACKTESTING', '{}', 'SYSTEM') ON CONFLICT DO NOTHING"))
            
            # Additional versions to populate Mortality Funnel
            session.execute(text("INSERT INTO igtr.setup_versions (version_id, instance_id, status, parameters_jsonb, owner_id) VALUES ('VAL_VER_REJ', 'VAL_INST', 'REJECTED', '{}', 'SYSTEM') ON CONFLICT DO NOTHING"))
            session.execute(text("INSERT INTO igtr.setup_versions (version_id, instance_id, status, parameters_jsonb, owner_id) VALUES ('VAL_VER_PROM', 'VAL_INST', 'PROMOTED', '{}', 'SYSTEM') ON CONFLICT DO NOTHING"))
            
            # Make sure we have PROMOTED setup in igtr.setup_promotions
            session.execute(text("INSERT INTO igtr.setup_promotions (promotion_id, version_id, promoted_by, timestamp) VALUES ('PROM_1', 'VAL_VER_PROM', 'SYSTEM', NOW()) ON CONFLICT DO NOTHING"))
            
            session.commit()
        except Exception as e:
            session.rollback()
            print(f"Error mock data: {e}")

        print("--- 1. DASHBOARD ENDPOINTS ---")
        try:
            pipeline = session.execute(text("SELECT COUNT(*) FROM igtr.setup_promotions")).scalar()
            report["validations"]["dashboard_pipeline"] = {"igtr_promotions_count": pipeline}
            print(f"Dashboard Pipeline Count: {pipeline}")
        except Exception as e:
            session.rollback()
            print(f"Error dashboard: {e}")

        print("\n--- 2. PROMOTION ENGINE ---")
        try:
            # Test Insufficient Trades
            res1 = PromotionEngine.evaluate_and_promote(session, "VAL_VER")
            print(f"Test Insufficient Trades: {res1['verdict']}")
            
            # Insert Trades for VAL_VER
            for i in range(50):
                session.execute(text(f"INSERT INTO igtr.setup_trades (trade_id, version_id, net_pnl, gross_pnl, entry_price, exit_price, entry_timestamp, exit_timestamp, capital_used) VALUES ('TR_{i}', 'VAL_VER', 100, 100, 10, 11, NOW(), NOW(), 15000) ON CONFLICT DO NOTHING"))
            session.commit()
            
            res2 = PromotionEngine.evaluate_and_promote(session, "VAL_VER")
            print(f"Test Failed Criteria: {res2['verdict']}")
            if len(res2['checks']) > 0:
                print(f"Failing reasons: {res2['checks'][-1]}")
            
            report["validations"]["promotion_engine"] = {
                "insufficient_trades": res1["verdict"],
                "failed_criteria": res2["verdict"],
                "checks": res2["checks"]
            }
        except Exception as e:
            session.rollback()
            print(f"Error promotion: {e}")

        print("\n--- 3. AI RESEARCH PACKET ---")
        try:
            metrics = {"winrate": 0.40, "sharpe": 0.8, "sortino": 0.5, "profit_factor": 1.1, "max_drawdown": 0.15}
            packet = AIResearchPacketBuilder.build_packet(session, "VAL_VER", "VAL_INST", metrics)
            print(f"Packet Keys: {list(packet.keys())}")
            print(f"Weak Metrics: {packet['weak_metrics']}")
            report["validations"]["ai_packet"] = {
                "keys": list(packet.keys()),
                "weak_metrics": packet["weak_metrics"]
            }
        except Exception as e:
            session.rollback()
            print(f"Error AI packet: {e}")

        print("\n--- 5. MORTALITY FUNNEL ---")
        try:
            funnel = MortalityFunnelEngine.compute_funnel(session)
            print(f"Funnel Stages: {funnel['funnel']}")
            report["validations"]["mortality_funnel"] = funnel["funnel"]
        except Exception as e:
            session.rollback()
            print(f"Error funnel: {e}")

        print("\n--- 6. INDICATION ENGINE ---")
        try:
            # We mock market_bars for TEST.SA so IndicationEngine finds data
            for i in range(100):
                session.execute(text("INSERT INTO market.market_bars (symbol, timeframe, time, open, high, low, close, volume) VALUES ('TEST.SA', '1h', NOW() - (INTERVAL '1 hour' * :i), 10, 11, 9, 10, 100) ON CONFLICT DO NOTHING"), {"i": i})
            session.commit()
            
            ind = IndicationEngine.generate_top3_indications(session)
            print(f"Indication Engine Status: {ind['status']}")
            report["validations"]["indication_engine"] = ind["status"]
            if ind['status'] == 'SUCCESS':
                print(f"Found indications: {len(ind['indications'])}")
        except Exception as e:
            session.rollback()
            print(f"Error indication: {e}")

        print("\n--- 7. AGENTS ---")
        try:
            from src.core.sovereign_agents import IGTRPromotionOfficer
            agent_res = IGTRPromotionOfficer.evaluate_for_promotion(session, "VAL_VER")
            print(f"Promotion Officer Verdict: {agent_res['verdict']}")
            report["validations"]["agents"] = {"promotion_officer": agent_res["verdict"]}
        except Exception as e:
            session.rollback()
            print(f"Error agents: {e}")

        with open("scratch/validation_report.json", "w") as f:
            json.dump(report, f, indent=2)

if __name__ == "__main__":
    run_validations()
