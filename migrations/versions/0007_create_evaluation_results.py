"""Create evaluation results table."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0007_create_evaluation_results"
down_revision: str | None = "0006_create_evaluation_runs"
branch_labels: None = None
depends_on: None = None


def upgrade() -> None:
    op.create_table(
        "evaluation_results",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("evaluation_run_id", sa.BigInteger(), nullable=False),
        sa.Column("test_case_id", sa.BigInteger(), nullable=False),
        sa.Column("evaluator_name", sa.String(255), nullable=False),
        sa.Column("evaluator_version", sa.String(255), nullable=False),
        sa.Column("metric_name", sa.String(255), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("passed", sa.Boolean(), nullable=False),
        sa.Column(
            "details",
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
        sa.CheckConstraint(
            "length(evaluator_name) > 0",
            name="evaluation_results_evaluator_name_not_empty",
        ),
        sa.CheckConstraint(
            "length(evaluator_version) > 0",
            name="evaluation_results_evaluator_version_not_empty",
        ),
        sa.CheckConstraint(
            "length(metric_name) > 0", name="evaluation_results_metric_name_not_empty"
        ),
        sa.ForeignKeyConstraint(
            ["evaluation_run_id"], ["evaluation_runs.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["test_case_id"], ["test_cases.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_evaluation_results_evaluation_run_id",
        "evaluation_results",
        ["evaluation_run_id"],
    )
    op.create_index(
        "ix_evaluation_results_test_case_id", "evaluation_results", ["test_case_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_evaluation_results_test_case_id", table_name="evaluation_results")
    op.drop_index(
        "ix_evaluation_results_evaluation_run_id", table_name="evaluation_results"
    )
    op.drop_table("evaluation_results")
