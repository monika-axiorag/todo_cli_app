"""add role to users

Revision ID: 0671acab1d6e
Revises: 3e4e4a657922
Create Date: 2026-04-28 09:22:00.510754

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0671acab1d6e'
down_revision: Union[str, None] = '3e4e4a657922'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column(
        "users",
        sa.Column(
            "role",
            sa.String(),
            nullable=False,
            server_default="user"
        ),
        schema="todo"
    )


def downgrade():
    op.drop_column("users", "role", schema="todo")
