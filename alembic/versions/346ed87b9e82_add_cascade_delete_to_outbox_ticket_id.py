"""add cascade delete to outbox.ticket_id

Revision ID: 346ed87b9e82
Revises: 07f1b8067a4b
Create Date: ...

"""
from alembic import op
import sqlalchemy as sa


revision = '346ed87b9e82'
down_revision = '07f1b8067a4b'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint('outbox_ticket_id_fkey', 'outbox', type_='foreignkey')
    op.create_foreign_key(
        'outbox_ticket_id_fkey', 'outbox', 'tickets',
        ['ticket_id'], ['id'], ondelete='CASCADE'
    )


def downgrade() -> None:
    op.drop_constraint('outbox_ticket_id_fkey', 'outbox', type_='foreignkey')
    op.create_foreign_key(
        'outbox_ticket_id_fkey', 'outbox', 'tickets',
        ['ticket_id'], ['id']
    )