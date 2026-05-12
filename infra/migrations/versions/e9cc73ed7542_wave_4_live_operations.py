"""Wave 4 Live Operations

Revision ID: e9cc73ed7542
Revises: 7f450979fe0a
Create Date: 2026-05-12 08:53:27.346661

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e9cc73ed7542'
down_revision: Union[str, Sequence[str], None] = '7f450979fe0a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'trading_sessions',
        sa.Column('session_id', sa.String(36), primary_key=True),
        sa.Column('session_date', sa.DateTime(timezone=True), index=True),
        sa.Column('market', sa.String(20), server_default='B3'),
        sa.Column('market_open', sa.DateTime(timezone=True)),
        sa.Column('market_close', sa.DateTime(timezone=True)),
        sa.Column('entry_cutoff', sa.DateTime(timezone=True)),
        sa.Column('status', sa.String(20), server_default='SCHEDULED'),
        sa.Column('is_holiday', sa.Boolean(), server_default='false'),
        sa.Column('signals_received', sa.Integer(), server_default='0'),
        sa.Column('orders_executed', sa.Integer(), server_default='0'),
        sa.Column('orders_rejected', sa.Integer(), server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )

    op.create_table(
        'capital_allocations',
        sa.Column('allocation_id', sa.String(36), primary_key=True),
        sa.Column('bucket_name', sa.String(50), unique=True, index=True),
        sa.Column('total_allocated', sa.Float()),
        sa.Column('current_exposure', sa.Float(), server_default='0'),
        sa.Column('max_exposure_pct', sa.Float(), server_default='0.3'),
        sa.Column('heat_score', sa.Float(), server_default='0'),
        sa.Column('status', sa.String(20), server_default='ACTIVE'),
        sa.Column('updated_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )

    op.create_table(
        'reconciliation_logs',
        sa.Column('recon_id', sa.String(36), primary_key=True),
        sa.Column('recon_type', sa.String(30), index=True),
        sa.Column('signal_id', sa.String(36), nullable=True, index=True),
        sa.Column('order_id', sa.String(36), nullable=True),
        sa.Column('status', sa.String(20)),
        sa.Column('drift_pct', sa.Float(), nullable=True),
        sa.Column('details', sa.JSON(), nullable=True),
        sa.Column('checked_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )

    op.create_table(
        'operational_incidents',
        sa.Column('incident_id', sa.String(36), primary_key=True),
        sa.Column('severity', sa.String(10), index=True),
        sa.Column('category', sa.String(30), index=True),
        sa.Column('description', sa.String(500)),
        sa.Column('details', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(20), server_default='OPEN'),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )


def downgrade() -> None:
    op.drop_table('operational_incidents', schema='igtr')
    op.drop_table('reconciliation_logs', schema='igtr')
    op.drop_table('capital_allocations', schema='igtr')
    op.drop_table('trading_sessions', schema='igtr')

