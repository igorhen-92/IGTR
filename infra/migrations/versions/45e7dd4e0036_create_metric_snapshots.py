"""create metric_snapshots

Revision ID: 45e7dd4e0036
Revises: a1b2c3d4e5f6
Create Date: 2026-05-13 12:58:24.841821

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '45e7dd4e0036'
down_revision: Union[str, Sequence[str], None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'metric_snapshots',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('metric_snapshot_id', sa.String(length=100), nullable=False, unique=True),
        sa.Column('setup_version_id', sa.String(length=100), nullable=False),
        sa.Column('product_id', sa.String(length=50), nullable=False),
        sa.Column('instrument_id', sa.String(length=50), nullable=False),
        sa.Column('promotion_id', sa.String(length=100), nullable=True),
        sa.Column('evolution_run_id', sa.String(length=100), nullable=True),
        sa.Column('phase', sa.String(length=50), nullable=False),
        sa.Column('timeframe', sa.String(length=20), nullable=False),
        sa.Column('source_trade_count', sa.Integer(), nullable=False),
        sa.Column('source_trade_list_hash', sa.String(length=128), nullable=False),
        sa.Column('source_market_data_hash', sa.String(length=128), nullable=False),
        sa.Column('market_data_snapshot_id', sa.String(length=100), nullable=True),
        sa.Column('calculated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metric_payload_json', sa.JSON(), nullable=True),
        sa.Column('win_rate', sa.Float(), nullable=True),
        sa.Column('gross_pnl', sa.Float(), nullable=True),
        sa.Column('net_pnl', sa.Float(), nullable=True),
        sa.Column('annual_net_pnl', sa.Float(), nullable=True),
        sa.Column('gross_sharpe', sa.Float(), nullable=True),
        sa.Column('net_sharpe', sa.Float(), nullable=True),
        sa.Column('gross_sortino', sa.Float(), nullable=True),
        sa.Column('net_sortino', sa.Float(), nullable=True),
        sa.Column('profit_factor', sa.Float(), nullable=True),
        sa.Column('max_drawdown', sa.Float(), nullable=True),
        sa.Column('expectancy', sa.Float(), nullable=True),
        sa.Column('trade_count', sa.Integer(), nullable=False),
        sa.Column('total_cost', sa.Float(), nullable=True),
        sa.Column('spread_impact', sa.Float(), nullable=True),
        sa.Column('slippage_impact', sa.Float(), nullable=True),
        sa.Column('oos_score', sa.Float(), nullable=True),
        sa.Column('wfa_score', sa.Float(), nullable=True),
        sa.Column('degradation_ratio', sa.Float(), nullable=True),
        sa.Column('evidence_ref', sa.String(length=200), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('version', sa.Integer(), nullable=False, default=1),
        sa.Column('source_of_truth', sa.String(length=50), nullable=True),
        schema='igtr'
    )
    
    op.create_index('ix_igtr_metric_snapshots_setup_version_id', 'metric_snapshots', ['setup_version_id'], schema='igtr')
    op.create_index('ix_igtr_metric_snapshots_product_id', 'metric_snapshots', ['product_id'], schema='igtr')
    op.create_index('ix_igtr_metric_snapshots_instrument_id', 'metric_snapshots', ['instrument_id'], schema='igtr')
    op.create_index('ix_igtr_metric_snapshots_phase', 'metric_snapshots', ['phase'], schema='igtr')
    op.create_index('ix_igtr_metric_snapshots_calculated_at', 'metric_snapshots', ['calculated_at'], schema='igtr')
    
    op.create_foreign_key(
        'fk_metric_snapshots_setup_version_id_setup_versions',
        'metric_snapshots', 'setup_versions',
        ['setup_version_id'], ['version_id'],
        source_schema='igtr', referent_schema='igtr',
        ondelete='RESTRICT'
    )
    op.create_foreign_key(
        'fk_metric_snapshots_product_id_setup_products',
        'metric_snapshots', 'setup_products',
        ['product_id'], ['product_id'],
        source_schema='igtr', referent_schema='igtr',
        ondelete='RESTRICT'
    )


def downgrade() -> None:
    op.drop_table('metric_snapshots', schema='igtr')
