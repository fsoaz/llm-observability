"""Create evaluation runs table."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006_create_evaluation_runs"
down_revision: str | None = "0005_create_experiments"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    op.create_table(
        "evaluation_runs",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("experiment_id", sa.BigInteger(), nullable=False),
        sa.Column("dataset_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(16), server_default="pending", nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("total_cases", sa.Integer(), server_default="0", nullable=False),
        sa.Column("successful_cases", sa.Integer(), server_default="0", nullable=False),
        sa.Column("failed_cases", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "metadata",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'running', 'completed', 'failed', 'cancelled')",
            name="evaluation_runs_status_valid",
        ),
        sa.CheckConstraint(
            "total_cases >= 0 AND successful_cases >= 0 AND failed_cases >= 0",
            name="evaluation_runs_counts_nonnegative",
        ),
        sa.CheckConstraint(
            "successful_cases + failed_cases <= total_cases",
            name="evaluation_runs_counts_within_total",
        ),
        sa.CheckConstraint(
            "(status = 'pending' AND started_at IS NULL "
            "AND completed_at IS NULL) OR "
            "(status = 'running' AND started_at IS NOT NULL "
            "AND completed_at IS NULL) OR "
            "(status IN ('completed', 'failed', 'cancelled') "
            "AND started_at IS NOT NULL AND completed_at IS NOT NULL)",
            name="evaluation_runs_timestamps_match_status",
        ),
        sa.ForeignKeyConstraint(["dataset_id"], ["datasets.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["experiment_id"], ["experiments.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_evaluation_runs_dataset_id", "evaluation_runs", ["dataset_id"])
    op.create_index(
        "ix_evaluation_runs_experiment_id", "evaluation_runs", ["experiment_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_evaluation_runs_experiment_id", table_name="evaluation_runs")
    op.drop_index("ix_evaluation_runs_dataset_id", table_name="evaluation_runs")
    op.drop_table("evaluation_runs")
