"""Apply sovereign refinement W1 migration directly."""
import sys, os
sys.path.insert(0, os.path.abspath('.'))
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

db = SovereignDatabaseManager()
with db.get_session() as session:
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS igtr.promotion_criteria (
            criteria_id VARCHAR(36) PRIMARY KEY,
            product_id VARCHAR(36),
            gate_type VARCHAR(20) NOT NULL DEFAULT 'PROMOTION',
            min_winrate FLOAT DEFAULT 0.60,
            min_sharpe FLOAT DEFAULT 1.5,
            min_sortino FLOAT DEFAULT 1.0,
            min_pnl_annual_brl FLOAT DEFAULT 40000.0,
            min_profit_factor FLOAT DEFAULT 1.5,
            max_drawdown_pct FLOAT DEFAULT 0.30,
            min_sample_size INTEGER DEFAULT 30,
            min_oos_degradation_ratio FLOAT DEFAULT 0.50,
            require_wfa BOOLEAN DEFAULT true,
            require_ai_audit BOOLEAN DEFAULT true,
            require_evidence BOOLEAN DEFAULT true,
            require_human_review BOOLEAN DEFAULT false,
            require_market_data_fresh BOOLEAN DEFAULT true,
            market_data_max_age_hours INTEGER DEFAULT 48,
            require_no_freeze BOOLEAN DEFAULT true,
            max_cluster_correlation FLOAT DEFAULT 0.70,
            is_active BOOLEAN DEFAULT true,
            owner_id VARCHAR(100) DEFAULT 'OWNER',
            created_at TIMESTAMPTZ DEFAULT NOW(),
            updated_at TIMESTAMPTZ DEFAULT NOW()
        )
    """))
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS igtr.promotion_evaluations (
            evaluation_id VARCHAR(36) PRIMARY KEY,
            version_id VARCHAR(36) NOT NULL,
            criteria_id VARCHAR(36) NOT NULL,
            verdict VARCHAR(30) NOT NULL,
            evaluated_metrics JSON,
            failing_criteria JSON,
            passing_criteria JSON,
            evaluator VARCHAR(100) DEFAULT 'SYSTEM',
            created_at TIMESTAMPTZ DEFAULT NOW()
        )
    """))
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS igtr.indication_snapshots (
            indication_id VARCHAR(36) PRIMARY KEY,
            rank INTEGER NOT NULL,
            setup_version_id VARCHAR(36) NOT NULL,
            ticker VARCHAR(20) NOT NULL,
            direction VARCHAR(10) NOT NULL,
            entry_price FLOAT,
            stop_loss FLOAT,
            take_profit FLOAT,
            winrate FLOAT,
            sharpe FLOAT,
            scientific_score FLOAT,
            regime VARCHAR(30),
            confidence FLOAT,
            signal_timestamp TIMESTAMPTZ,
            market_data_age_hours FLOAT,
            snapshot_timestamp TIMESTAMPTZ DEFAULT NOW(),
            batch_id VARCHAR(36)
        )
    """))
    # Defaults
    session.execute(text("""
        INSERT INTO igtr.promotion_criteria (criteria_id, gate_type, min_winrate, min_sharpe, min_sortino, min_pnl_annual_brl, min_profit_factor, max_drawdown_pct, min_sample_size, owner_id)
        VALUES ('default-promotion-v1', 'PROMOTION', 0.60, 1.5, 1.0, 40000.0, 1.5, 0.30, 30, 'OWNER')
        ON CONFLICT (criteria_id) DO NOTHING
    """))
    session.execute(text("""
        INSERT INTO igtr.promotion_criteria (criteria_id, gate_type, min_winrate, min_sharpe, min_sortino, min_pnl_annual_brl, min_profit_factor, max_drawdown_pct, min_sample_size, require_wfa, require_ai_audit, require_evidence, owner_id)
        VALUES ('default-discovery-v1', 'DISCOVERY', 0.40, 0.5, 0.0, 0.0, 1.0, 0.50, 10, false, false, false, 'SYSTEM')
        ON CONFLICT (criteria_id) DO NOTHING
    """))
    session.execute(text("UPDATE alembic_version SET version_num = 'a1b2c3d4e5f6'"))
    session.commit()
    
    v = session.execute(text('SELECT version_num FROM alembic_version')).scalar()
    print('Alembic head: ' + str(v))
    cnt = session.execute(text('SELECT COUNT(*) FROM igtr.promotion_criteria')).scalar()
    print('Promotion criteria rows: ' + str(cnt))
    cnt2 = session.execute(text('SELECT COUNT(*) FROM igtr.indication_snapshots')).scalar()
    print('Indication snapshots: ' + str(cnt2))
    print('Migration OK')
