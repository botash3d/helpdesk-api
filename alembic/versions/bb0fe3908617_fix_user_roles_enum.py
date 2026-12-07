"""fix user roles enum

Revision ID: bb0fe3908617
Revises: 3c91eb29f044
Create Date: 2026-12-05 14:05:00.323320

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bb0fe3908617'
down_revision: Union[str, Sequence[str], None] = '3c91eb29f044'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Rename the old type out of the way
    op.execute("ALTER TYPE user_role RENAME TO user_role_old")

    # 2. Create the new type with the desired values
    op.execute("CREATE TYPE user_role AS ENUM ('customer', 'agent')")

    # 3. Switch the column to the new type, mapping old values to new ones
    op.execute("""
        ALTER TABLE users
        ALTER COLUMN role TYPE user_role
        USING (
            CASE role::text
                WHEN 'admin' THEN 'agent'
                WHEN 'user' THEN 'customer'
            END
        )::user_role
    """)

    # 4. Drop the old type
    op.execute("DROP TYPE user_role_old")


def downgrade() -> None:
    op.execute("ALTER TYPE user_role RENAME TO user_role_new")
    op.execute("CREATE TYPE user_role AS ENUM ('admin', 'user')")
    op.execute("""
        ALTER TABLE users
        ALTER COLUMN role TYPE user_role
        USING (
            CASE role::text
                WHEN 'agent' THEN 'admin'
                WHEN 'customer' THEN 'user'
            END
        )::user_role
    """)
    op.execute("DROP TYPE user_role_new")