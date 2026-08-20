"""SQLAlchemy experiment model."""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.models.base import Base


class ExperimentModel(Base):
    """Persisted experiment configuration."""

    __tablename__ = "experiments"
    __table_args__ = (
        CheckConstraint("length(name) > 0", name="experiments_name_not_empty"),
        CheckConstraint(
            "length(git_commit) > 0", name="experiments_git_commit_not_empty"
        ),
        CheckConstraint(
            "length(prompt_version) > 0", name="experiments_prompt_version_not_empty"
        ),
        CheckConstraint("length(model) > 0", name="experiments_model_not_empty"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("projects.id", ondelete="RESTRICT"),
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255))
    configuration: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    git_commit: Mapped[str] = mapped_column(String(255))
    prompt_version: Mapped[str] = mapped_column(String(255))
    model: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
