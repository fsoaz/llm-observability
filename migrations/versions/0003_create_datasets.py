"""Create datasets table.

Revision ID: 0003_create_datasets
Revises: 0002_create_projects
Create Date: 2026-08-20
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_create_datasets"
down_revision: str | None = "0002_create_projects"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    """Create the immutable dataset-version table."""

    op.create_table(
        "datasets",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("project_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.CheckConstraint("length(name) > 0", name="datasets_name_not_empty"),
        sa.CheckConstraint(
            "length(version) > 0",
            name="datasets_version_not_empty",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "name",
            "version",
            name="datasets_project_name_version_key",
        ),
    )
    op.create_index(
        "ix_datasets_project_id",
        "datasets",
        ["project_id"],
        unique=False,
    )


def downgrade() -> None:
    """Drop the datasets table."""

    op.drop_index("ix_datasets_project_id", table_name="datasets")
    op.drop_table("datasets")
