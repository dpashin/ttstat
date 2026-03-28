"""rename delta to player1_delta and add player2_delta

Revision ID: add_player2_delta
Revises: 4985196928c2
Create Date: 2026-03-26 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "add_player2_delta"
down_revision: str | Sequence[str] | None = "4985196928c2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column("matches", "delta", new_column_name="player1_delta")
    op.add_column(
        "matches", sa.Column("player2_delta", sa.Numeric(precision=10, scale=2), nullable=True)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("matches", "player2_delta")
    op.alter_column("matches", "player1_delta", new_column_name="delta")
