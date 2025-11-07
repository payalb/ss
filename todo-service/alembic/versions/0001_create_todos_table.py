"""create todos table

Revision ID: 0001_create_todos
Revises: 
Create Date: 2025-11-07 00:00:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0001_create_todos"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "todos",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.create_index("ix_todos_id", "todos", ["id"], unique=False)
    op.create_index("ix_todos_title", "todos", ["title"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_todos_title", table_name="todos")
    op.drop_index("ix_todos_id", table_name="todos")
    op.drop_table("todos")


