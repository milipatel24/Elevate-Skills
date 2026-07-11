"""add_feedback_and_suggestion_columns_to_courses

Revision ID: 2397b391e265
Revises: 6df7c1f05a8c
Create Date: 2026-07-07 16:47:00.182371

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2397b391e265'
down_revision: Union[str, Sequence[str], None] = '6df7c1f05a8c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('courses', sa.Column('rejection_reason', sa.Text(), nullable=True))
    op.add_column('courses', sa.Column('admin_feedback', sa.Text(), nullable=True))

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('courses', 'admin_feedback')
    op.drop_column('courses', 'rejection_reason')
