"""uppercase course numbers

Revision ID: 8dc666767a5e
Revises: 03d188e679f4
Create Date: 2026-12-17 11:59:44.783112

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8dc666767a5e"
down_revision: str | Sequence[str] | None = "03d188e679f4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

NUMBER_COLUMNS = (
    ("learningunit", "number"),
    ("course", "number"),
    ("courselecturerlink", "course_number"),
    ("rating", "course_number"),
    ("courseembedding", "number"),
)


def upgrade() -> None:
    """Store every course number uppercase, as the scraper now does."""
    for table, column in NUMBER_COLUMNS:
        op.execute(
            f"UPDATE {table} SET {column} = upper({column}) WHERE {column} != upper({column})"
        )


def downgrade() -> None:
    """The original casing is not kept, so there is nothing to undo."""
