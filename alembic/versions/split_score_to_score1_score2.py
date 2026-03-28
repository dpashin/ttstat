"""split score to score1 and score2

Revision ID: split_score_to_score1_score2
Revises: add_player2_delta
Create Date: 2026-03-27 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "split_score_to_score1_score2"
down_revision: str | Sequence[str] | None = "add_player2_delta"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Split score column into score1 and score2."""
    op.add_column(
        "matches", sa.Column("score1", sa.String(length=10), nullable=False, server_default="0")
    )
    op.add_column(
        "matches", sa.Column("score2", sa.String(length=10), nullable=False, server_default="0")
    )

    op.execute(
        "UPDATE matches SET score1 = split_part(score, ':', 1), score2 = split_part(score, ':', 2) WHERE score IS NOT NULL"
    )

    op.alter_column("matches", "score1", nullable=False, server_default=None)
    op.alter_column("matches", "score2", nullable=False, server_default=None)
    op.drop_column("matches", "score")


def downgrade() -> None:
    """Restore score column from score1 and score2."""
    op.add_column("matches", sa.Column("score", sa.String(length=10), nullable=False))

    op.execute(
        "UPDATE matches SET score = score1 || ':' || score2 WHERE score1 IS NOT NULL AND score2 IS NOT NULL"
    )

    op.drop_column("matches", "score2")
    op.drop_column("matches", "score1")
