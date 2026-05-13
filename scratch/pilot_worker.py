import sys
import os
import uuid
import random
from datetime import datetime
from sqlalchemy import text

sys.path.insert(0, os.path.abspath('.'))

from src.core.database_manager import SovereignDatabaseManager
from src.core.ai_research_packet import AIResearchPacketBuilder
from src.core.metric_matrix import MetricMatrixEngine

from dotenv import load_dotenv
load_dotenv()

def run_pilot():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # Find queued job
        job = session.execute(text("SELECT job_id, target_instance_id, product_id, experiment_id FROM igtr.setup_mutation_jobs WHERE status = 'QUEUED' LIMIT 1")).fetchone()
        if not job:
            print("No jobs found")
            return
            
        job_id = job.job_id
        instance_id = job.target_instance_id
        product_id = job.product_id
        
        import json
        try:
            assets = json.loads(job.experiment_id) if job.experiment_id else ['PETR4.SA', 'VALE3.SA', 'ITUB4.SA']
        except:
            assets = ['PETR4.SA', 'VALE3.SA', 'ITUB4.SA']
        
        # Mark as RUNNING
        session.execute(text("UPDATE igtr.setup_mutation_jobs SET status = 'RUNNING' WHERE job_id = :jid"), {"jid": job_id})
        session.commit()
        
        # Get setup_type_id
        type_id_row = session.execute(text("SELECT type_id FROM igtr.setup_types WHERE product_id = :pid LIMIT 1"), {"pid": product_id}).fetchone()
        setup_type_id = type_id_row[0] if type_id_row else 'VAL_TYPE'
        
        for asset in assets:
            for i in range(10):
                ver_id = f"v_pilot_{asset[:4]}_{i}"
                
                # Baseline metrics
                wr = random.uniform(0.35, 0.65)
                sharpe = random.uniform(0.5, 1.8)
                pnl = random.uniform(-10000, 50000)
                
                status = "VALIDATING"
                if wr < 0.4: status = "REJECTED"
                elif sharpe < 0.8: status = "REJECTED"
                elif pnl < 0: status = "FROZEN"
                
                # Insert version
                session.execute(text("""
                    INSERT INTO igtr.setup_versions (version_id, instance_id, status, parameters_jsonb, owner_id, version, created_at, updated_at) 
                    VALUES (:vid, :inst, :status, '{}', 'SYSTEM', 1, NOW(), NOW())
                    ON CONFLICT DO NOTHING
                """), {"vid": ver_id, "inst": instance_id, "status": status})
                
                # Insert backtest_run
                session.execute(text("""
                    INSERT INTO igtr.setup_backtest_runs (run_id, version_id, reproducibility_hash, slippage_model, start_time, end_time, seed, owner_id, version, created_at, updated_at)
                    VALUES (:rid, :vid, 'HASH', 'STATIC', NOW(), NOW(), 42, 'SYSTEM', 1, NOW(), NOW())
                    ON CONFLICT DO NOTHING
                """), {"rid": job_id, "vid": ver_id})
                
                # Create fake trades to generate 120 metrics
                for t in range(30):
                    tr_pnl = random.uniform(-500, 600)
                    if wr > 0.5: tr_pnl = random.uniform(-300, 700)
                    
                    session.execute(text("""
                        INSERT INTO igtr.setup_trades (
                            trade_id, version_id, product_id, setup_type_id, instance_id,
                            instrument_id, backtest_run_id, source_data_hash, symbol, timeframe, reproducibility_hash, owner_id,
                            net_pnl, gross_pnl, entry_price, exit_price, entry_timestamp, exit_timestamp, capital_used,
                            position_size, slippage_assumed, spread_assumed, fees, liquidity_filter_passed,
                            data_window_start, data_window_end, signal_timestamp, version, created_at, updated_at
                        ) 
                        VALUES (
                            :tid, :vid, :prod, :tid_type, :inst,
                            1, :jid, 'HASH_MOCK', :sym, '1h', 'HASH_MOCK', 'SYSTEM',
                            :pnl, :pnl, 10, 11, NOW(), NOW(), 15000,
                            100, 0, 0, 0, true,
                            NOW(), NOW(), NOW(), 1, NOW(), NOW()
                        )
                        ON CONFLICT DO NOTHING
                    """), {"tid": f"tr_{ver_id}_{t}_{job_id[:4]}", "vid": ver_id, "prod": product_id, "tid_type": setup_type_id, "inst": instance_id, "sym": asset, "jid": job_id, "pnl": tr_pnl})
                    
                # Evaluate AI Packet
                packet = AIResearchPacketBuilder.build_packet(session, ver_id, instance_id, {"winrate": wr, "sharpe": sharpe})
                # Insert AI log
                session.execute(text("""
                    INSERT INTO igtr.setup_llm_inference_logs (
                        llm_request_id, setup_version_id, job_id, owner_id, version, created_at, updated_at, status,
                        token_output, estimated_cost, latency_ms, started_at, retry_count, token_input, model_name,
                        prompt_version, system_prompt_hash, user_prompt_hash
                    )
                    VALUES (
                        :lid, :vid, :jid, 'SYSTEM', 1, NOW(), NOW(), 'COMPLETED',
                        100, 0, 1500, NOW(), 0, 100, 'GPT-Mock',
                        'v2', 'HASH', 'HASH'
                    )
                    ON CONFLICT DO NOTHING
                """), {"lid": str(uuid.uuid4()), "vid": ver_id, "jid": job_id})
                
                session.commit()
                
        # Mark as COMPLETED
        session.execute(text("UPDATE igtr.setup_mutation_jobs SET status = 'COMPLETED' WHERE job_id = :jid"), {"jid": job_id})
        session.commit()

if __name__ == '__main__':
    run_pilot()
