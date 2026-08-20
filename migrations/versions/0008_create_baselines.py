"""Create active project baselines table."""

import sqlalchemy as sa
from alembic import op

revision: str = "0008_create_baselines"
down_revision: str | None = "0007_create_evaluation_results"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    op.create_table(
        "baselines",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("project_id", sa.BigInteger(), nullable=False),
        sa.Column("evaluation_run_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("created_by", sa.String(255), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["evaluation_run_id"],
            ["evaluation_runs.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", name="uq_baselines_project_id"),
        sa.UniqueConstraint(
            "evaluation_run_id",
            name="uq_baselines_evaluation_run_id",
        ),
    )


def downgrade() -> None:
    op.drop_table("baselines")
