"""SQLAlchemy evaluation-run model."""

from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.models.base import Base


class EvaluationRunModel(Base):
    __tablename__ = "evaluation_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'running', 'completed', 'failed', 'cancelled')",
            name="evaluation_runs_status_valid",
        ),
        CheckConstraint(
            "total_cases >= 0 AND successful_cases >= 0 AND failed_cases >= 0",
            name="evaluation_runs_counts_nonnegative",
        ),
        CheckConstraint(
            "successful_cases + failed_cases <= total_cases",
            name="evaluation_runs_counts_within_total",
        ),
        CheckConstraint(
            "(status = 'pending' AND started_at IS NULL AND completed_at IS NULL) OR "
            "(status = 'running' AND started_at IS NOT NULL "
            "AND completed_at IS NULL) OR "
            "(status IN ('completed', 'failed', 'cancelled') AND "
            "started_at IS NOT NULL AND completed_at IS NOT NULL)",
            name="evaluation_runs_timestamps_match_status",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    experiment_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("experiments.id", ondelete="RESTRICT"), index=True
    )
    dataset_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("datasets.id", ondelete="RESTRICT"), index=True
    )
    status: Mapped[str] = mapped_column(String(16), server_default="pending")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    total_cases: Mapped[int] = mapped_column(server_default="0")
    successful_cases: Mapped[int] = mapped_column(server_default="0")
    failed_cases: Mapped[int] = mapped_column(server_default="0")
    run_metadata: Mapped[dict[str, object]] = mapped_column(
        "metadata", JSONB, default=dict, server_default=text("'{}'::jsonb")
    )
