"""Create projects table.

Revision ID: 0002_create_projects
Revises: 0001_initial
Create Date: 2026-08-20
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0002_create_projects"
down_revision: str | None = "0001_initial"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    """Create the projects table."""

    op.create_table(
        "projects",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("length(name) > 0", name="projects_name_not_empty"),
        sa.CheckConstraint(
            "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'",
            name="projects_slug_format",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_projects_slug", "projects", ["slug"], unique=True)


def downgrade() -> None:
    """Drop the projects table."""

    op.drop_index("ix_projects_slug", table_name="projects")
    op.drop_table("projects")
