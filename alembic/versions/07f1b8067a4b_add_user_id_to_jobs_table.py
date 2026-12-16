"""add user_id to jobs table

Revision ID: 07f1b8067a4b
Revises: 4c75c0589462
Create Date: 2026-12-16 13:23:28.678508

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '07f1b8067a4b'
down_revision: Union[str, Sequence[str], None] = '4c75c0589462'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('jobs', sa.Column('user_id', sa.Integer(), nullable=False))
    op.create_foreign_key(None, 'jobs', 'users', ['user_id'], ['id'], ondelete='CASCADE')


def downgrade() -> None:
    op.drop_constraint(None, 'jobs', type_='foreignkey')
    op.drop_column('jobs', 'user_id')
