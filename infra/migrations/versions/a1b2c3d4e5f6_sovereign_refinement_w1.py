"""W1 Sovereign Refinement: promotion_criteria + indication_snapshots

Revision ID: a1b2c3d4e5f6
Revises: 6dc8b36039f3
Create Date: 2026-05-12
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1b2c3d4e5f6'
down_revision = '6dc8b36039f3'
branch_labels = None
depends_on = None

def upgrade():
    # 1. Promotion Criteria (Owner-configurable thresholds)
    op.create_table(
        'promotion_criteria',
        sa.Column('criteria_id', sa.String(36), primary_key=True),
        sa.Column('product_id', sa.String(36), sa.ForeignKey('igtr.setup_products.product_id'), nullable=True),
        sa.Column('gate_type', sa.String(20), nullable=False, server_default='PROMOTION'),
        sa.Column('min_winrate', sa.Float, server_default='0.60'),
        sa.Column('min_sharpe', sa.Float, server_default='1.5'),
        sa.Column('min_sortino', sa.Float, server_default='1.0'),
        sa.Column('min_pnl_annual_brl', sa.Float, server_default='40000.0'),
        sa.Column('min_profit_factor', sa.Float, server_default='1.5'),
        sa.Column('max_drawdown_pct', sa.Float, server_default='0.30'),
        sa.Column('min_sample_size', sa.Integer, server_default='30'),
        sa.Column('min_oos_degradation_ratio', sa.Float, server_default='0.50'),
        sa.Column('require_wfa', sa.Boolean, server_default='true'),
        sa.Column('require_ai_audit', sa.Boolean, server_default='true'),
        sa.Column('require_evidence', sa.Boolean, server_default='true'),
        sa.Column('require_human_review', sa.Boolean, server_default='true'),
        sa.Column('require_market_data_fresh', sa.Boolean, server_default='true'),
        sa.Column('market_data_max_age_hours', sa.Integer, server_default='48'),
        sa.Column('require_no_freeze', sa.Boolean, server_default='true'),
        sa.Column('max_cluster_correlation', sa.Float, server_default='0.70'),
        sa.Column('is_active', sa.Boolean, server_default='true'),
        sa.Column('owner_id', sa.String(100), server_default='OWNER'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        schema='igtr'
    )
    
    # 2. Promotion Evaluations (audit trail of each evaluation)
    op.create_table(
        'promotion_evaluations',
        sa.Column('evaluation_id', sa.String(36), primary_key=True),
        sa.Column('version_id', sa.String(36), sa.ForeignKey('igtr.setup_versions.version_id'), nullable=False),
        sa.Column('criteria_id', sa.String(36), sa.ForeignKey('igtr.promotion_criteria.criteria_id'), nullable=False),
        sa.Column('verdict', sa.String(30), nullable=False),
        sa.Column('evaluated_metrics', sa.JSON, nullable=True),
        sa.Column('failing_criteria', sa.JSON, nullable=True),
        sa.Column('passing_criteria', sa.JSON, nullable=True),
        sa.Column('evaluator', sa.String(100), server_default='SYSTEM'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        schema='igtr'
    )
    
    # 3. Indication Snapshots (Top 3 results)
    op.create_table(
        'indication_snapshots',
        sa.Column('indication_id', sa.String(36), primary_key=True),
        sa.Column('rank', sa.Integer, nullable=False),
        sa.Column('setup_version_id', sa.String(36), sa.ForeignKey('igtr.setup_versions.version_id'), nullable=False),
        sa.Column('ticker', sa.String(20), nullable=False),
        sa.Column('direction', sa.String(10), nullable=False),
        sa.Column('entry_price', sa.Float, nullable=True),
        sa.Column('stop_loss', sa.Float, nullable=True),
        sa.Column('take_profit', sa.Float, nullable=True),
        sa.Column('winrate', sa.Float, nullable=True),
        sa.Column('sharpe', sa.Float, nullable=True),
        sa.Column('scientific_score', sa.Float, nullable=True),
        sa.Column('regime', sa.String(30), nullable=True),
        sa.Column('confidence', sa.Float, nullable=True),
        sa.Column('signal_timestamp', sa.DateTime(timezone=True), nullable=True),
        sa.Column('market_data_age_hours', sa.Float, nullable=True),
        sa.Column('snapshot_timestamp', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('batch_id', sa.String(36), nullable=True),
        schema='igtr'
    )
    
    # 4. Insert default Owner criteria
    op.execute("""
        INSERT INTO igtr.promotion_criteria (
            criteria_id, product_id, gate_type,
            min_winrate, min_sharpe, min_sortino, min_pnl_annual_brl,
            min_profit_factor, max_drawdown_pct, min_sample_size,
            min_oos_degradation_ratio, require_wfa, require_ai_audit,
            require_evidence, require_human_review, require_market_data_fresh,
            market_data_max_age_hours, require_no_freeze, max_cluster_correlation,
            is_active, owner_id
        ) VALUES (
            'default-promotion-v1', NULL, 'PROMOTION',
            0.60, 1.5, 1.0, 40000.0,
            1.5, 0.30, 30,
            0.50, true, true,
            true, false, true,
            48, true, 0.70,
            true, 'OWNER'
        )
    """)
    
    # 5. Insert default Discovery criteria
    op.execute("""
        INSERT INTO igtr.promotion_criteria (
            criteria_id, product_id, gate_type,
            min_winrate, min_sharpe, min_sortino, min_pnl_annual_brl,
            min_profit_factor, max_drawdown_pct, min_sample_size,
            min_oos_degradation_ratio, require_wfa, require_ai_audit,
            require_evidence, require_human_review, require_market_data_fresh,
            market_data_max_age_hours, require_no_freeze, max_cluster_correlation,
            is_active, owner_id
        ) VALUES (
            'default-discovery-v1', NULL, 'DISCOVERY',
            0.40, 0.5, 0.0, 0.0,
            1.0, 0.50, 10,
            0.30, false, false,
            false, false, false,
            168, false, 0.90,
            true, 'SYSTEM'
        )
    """)


def downgrade():
    op.drop_table('indication_snapshots', schema='igtr')
    op.drop_table('promotion_evaluations', schema='igtr')
    op.drop_table('promotion_criteria', schema='igtr')
