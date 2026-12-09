"""rename slu_id to email, owner_id to owner_email, testee_id to testee_email

Revision ID: 1475c85398f7
Revises: 5d3c2582a9fb
Create Date: 2026-12-08 14:13:28.230051

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1475c85398f7'
down_revision: Union[str, Sequence[str], None] = '5d3c2582a9fb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(table_name="pte_user", column_name="slu_id", new_column_name="email")
    op.alter_column(table_name="file", column_name="owner_id", new_column_name="owner_email")
    op.alter_column(table_name="result", column_name="testee_id", new_column_name="testee_email")


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(table_name="pte_user", column_name="email", new_column_name="slu_id")
    op.alter_column(table_name="file", column_name="owner_email", new_column_name="owner_id")
    op.alter_column(table_name="result", column_name="testee_email", new_column_name="testee_id")