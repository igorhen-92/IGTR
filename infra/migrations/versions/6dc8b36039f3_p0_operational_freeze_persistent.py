"""P0 Operational Freeze persistent

Revision ID: 6dc8b36039f3
Revises: e9cc73ed7542
Create Date: 2026-05-12

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6dc8b36039f3'
down_revision: Union[str, Sequence[str], None] = 'e9cc73ed7542'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'operational_freezes',
        sa.Column('freeze_id', sa.String(36), primary_key=True),
        sa.Column('freeze_scope', sa.String(30), index=True),
        sa.Column('freeze_reason', sa.String(500)),
        sa.Column('freeze_severity', sa.String(10), server_default='CRITICAL'),
        sa.Column('freeze_origin', sa.String(30), server_default='SYSTEM'),
        sa.Column('target_id', sa.String(36), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', index=True),
        sa.Column('freeze_expiration', sa.DateTime(timezone=True), nullable=True),
        sa.Column('manual_override', sa.Boolean(), server_default='false'),
        sa.Column('owner_id', sa.String(100), server_default='system_auto'),
        sa.Column('evidence_ref', sa.String(36), nullable=True),
        sa.Column('deactivated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('deactivated_by', sa.String(100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True)),
        schema='igtr'
    )


def downgrade() -> None:
    op.drop_table('operational_freezes', schema='igtr')
