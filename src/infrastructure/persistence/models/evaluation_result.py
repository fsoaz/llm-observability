"""SQLAlchemy evaluation-result model."""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.models.base import Base


class EvaluationResultModel(Base):
    """Persisted evaluator metric result."""

    __tablename__ = "evaluation_results"
    __table_args__ = (
        CheckConstraint(
            "length(evaluator_name) > 0",
            name="evaluation_results_evaluator_name_not_empty",
        ),
        CheckConstraint(
            "length(evaluator_version) > 0",
            name="evaluation_results_evaluator_version_not_empty",
        ),
        CheckConstraint(
            "length(metric_name) > 0",
            name="evaluation_results_metric_name_not_empty",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    evaluation_run_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("evaluation_runs.id", ondelete="RESTRICT"),
        index=True,
    )
    test_case_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("test_cases.id", ondelete="RESTRICT"),
        index=True,
    )
    evaluator_name: Mapped[str] = mapped_column(String(255))
    evaluator_version: Mapped[str] = mapped_column(String(255))
    metric_name: Mapped[str] = mapped_column(String(255))
    score: Mapped[float] = mapped_column(Float())
    passed: Mapped[bool] = mapped_column(Boolean())
    details: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
