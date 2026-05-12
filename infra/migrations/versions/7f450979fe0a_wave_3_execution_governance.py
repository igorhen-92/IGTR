"""Wave 3 Execution Governance

Revision ID: 7f450979fe0a
Revises: 8f7146b7a4ac
Create Date: 2026-05-11 23:50:32.481139

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7f450979fe0a'
down_revision: Union[str, Sequence[str], None] = '8f7146b7a4ac'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'execution_signals',
        sa.Column('signal_id', sa.String(36), primary_key=True),
        sa.Column('source', sa.String(50), index=True),
        sa.Column('instrument_ticker', sa.String(20), index=True),
        sa.Column('direction', sa.String(10)),
        sa.Column('signal_type', sa.String(20)),
        sa.Column('raw_payload', sa.JSON(), nullable=True),
        sa.Column('signal_hash', sa.String(64), unique=True, index=True),
        sa.Column('signal_timestamp', sa.DateTime(timezone=True)),
        sa.Column('received_at', sa.DateTime(timezone=True)),
        sa.Column('status', sa.String(20), server_default='RECEIVED'),
        schema='igtr'
    )

    op.create_table(
        'execution_orders',
        sa.Column('order_id', sa.String(36), primary_key=True),
        sa.Column('signal_id', sa.String(36), sa.ForeignKey('igtr.execution_signals.signal_id'), index=True),
        sa.Column('instrument_ticker', sa.String(20), index=True),
        sa.Column('direction', sa.String(10)),
        sa.Column('order_type', sa.String(20)),
        sa.Column('quantity', sa.Float()),
        sa.Column('intended_price', sa.Float(), nullable=True),
        sa.Column('broker_order_id', sa.String(100), nullable=True),
        sa.Column('broker_adapter', sa.String(50)),
        sa.Column('status', sa.String(20), server_default='PENDING'),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )

    op.create_table(
        'execution_fills',
        sa.Column('fill_id', sa.String(36), primary_key=True),
        sa.Column('order_id', sa.String(36), sa.ForeignKey('igtr.execution_orders.order_id'), index=True),
        sa.Column('fill_price', sa.Float()),
        sa.Column('fill_quantity', sa.Float()),
        sa.Column('slippage_bps', sa.Float(), server_default='0'),
        sa.Column('latency_ms', sa.Float(), server_default='0'),
        sa.Column('broker_fill_id', sa.String(100), nullable=True),
        sa.Column('broker_timestamp', sa.DateTime(timezone=True), nullable=True),
        sa.Column('filled_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )

    op.create_table(
        'risk_check_logs',
        sa.Column('check_id', sa.String(36), primary_key=True),
        sa.Column('signal_id', sa.String(36), sa.ForeignKey('igtr.execution_signals.signal_id'), index=True),
        sa.Column('verdict', sa.String(20)),
        sa.Column('rejection_reason', sa.String(200), nullable=True),
        sa.Column('max_loss_trade_ok', sa.Boolean(), server_default='true'),
        sa.Column('max_loss_day_ok', sa.Boolean(), server_default='true'),
        sa.Column('correlated_exposure_ok', sa.Boolean(), server_default='true'),
        sa.Column('kill_switch_ok', sa.Boolean(), server_default='true'),
        sa.Column('stale_signal_ok', sa.Boolean(), server_default='true'),
        sa.Column('checked_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )


def downgrade() -> None:
    op.drop_table('risk_check_logs', schema='igtr')
    op.drop_table('execution_fills', schema='igtr')
    op.drop_table('execution_orders', schema='igtr')
    op.drop_table('execution_signals', schema='igtr')
