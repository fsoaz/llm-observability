"""Create test cases table.

Revision ID: 0004_create_test_cases
Revises: 0003_create_datasets
Create Date: 2026-08-20
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004_create_test_cases"
down_revision: str | None = "0003_create_datasets"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    """Create the test_cases table and lookup indexes."""

    op.create_table(
        "test_cases",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("dataset_id", sa.BigInteger(), nullable=False),
        sa.Column("input", sa.Text(), nullable=False),
        sa.Column("expected_output", sa.Text(), nullable=True),
        sa.Column(
            "expected_context_ids",
            postgresql.JSONB(),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "tags",
            postgresql.JSONB(),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "metadata",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("length(input) > 0", name="test_cases_input_not_empty"),
        sa.ForeignKeyConstraint(["dataset_id"], ["datasets.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_test_cases_dataset_id", "test_cases", ["dataset_id"])
    op.create_index(
        "ix_test_cases_tags",
        "test_cases",
        ["tags"],
        postgresql_using="gin",
    )


def downgrade() -> None:
    """Drop the test_cases table."""

    op.drop_index("ix_test_cases_tags", table_name="test_cases", postgresql_using="gin")
    op.drop_index("ix_test_cases_dataset_id", table_name="test_cases")
    op.drop_table("test_cases")
