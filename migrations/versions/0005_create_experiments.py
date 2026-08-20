"""Create experiments table."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005_create_experiments"
down_revision: str | None = "0004_create_test_cases"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    op.create_table(
        "experiments",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("project_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column(
            "configuration",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("git_commit", sa.String(255), nullable=False),
        sa.Column("prompt_version", sa.String(255), nullable=False),
        sa.Column("model", sa.String(255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("length(name) > 0", name="experiments_name_not_empty"),
        sa.CheckConstraint(
            "length(git_commit) > 0", name="experiments_git_commit_not_empty"
        ),
        sa.CheckConstraint(
            "length(prompt_version) > 0", name="experiments_prompt_version_not_empty"
        ),
        sa.CheckConstraint("length(model) > 0", name="experiments_model_not_empty"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_experiments_project_id", "experiments", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_experiments_project_id", table_name="experiments")
    op.drop_table("experiments")
