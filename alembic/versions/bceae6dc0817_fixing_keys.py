"""fixing keys

Revision ID: bceae6dc0817
Revises: b5a2eaa6d8ec
Create Date: 2026-10-27 14:12:06.941415

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bceae6dc0817'
down_revision: Union[str, Sequence[str], None] = 'b5a2eaa6d8ec'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_primary_key("pte_user_pkey", "pte_user", ["slu_id"])
    op.create_primary_key("result_pkey", "result", ["image","test_file_hash", "testee_id"])


def downgrade() -> None:
    """Downgrade schema."""
    pass
