"""add auth fields to users

Revision ID: 9c2f4e7a1b30
Revises: 7c91992eaa31
Create Date: 2026-12-10 10:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9c2f4e7a1b30"
down_revision: Union[str, Sequence[str], None] = "7c91992eaa31"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add credentials and profile fields to ``users``.

    Columns are added nullable first so existing rows (seeded songs/tunings
    reference them) can be backfilled before NOT NULL is enforced.
    """
    op.add_column(
        "users",
        sa.Column("email", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column("hashed_password", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column("name", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column("current_tuning_id", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
    )

    # Legacy/dev rows get a unique placeholder email and an unusable password
    # hash ('!' is not a valid Argon2 hash, so verify_password() returns False).
    op.execute(
        """
        UPDATE users
        SET email = 'seed-' || id || '@example.invalid',
            hashed_password = '!'
        WHERE email IS NULL
        """
    )

    op.alter_column("users", "email", nullable=False)
    op.alter_column("users", "hashed_password", nullable=False)
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.alter_column("users", "is_active", server_default=None)


def downgrade() -> None:
    """Remove auth fields."""
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_column("users", "is_active")
    op.drop_column("users", "current_tuning_id")
    op.drop_column("users", "name")
    op.drop_column("users", "hashed_password")
    op.drop_column("users", "email")
